"""Shared reusable neural building blocks for Dual-Branch Cross-Attention & Ablations (UD08)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal, Sequence

import torch
import torch.nn as nn


@dataclass(frozen=True)
class FusionOutputs:
    """Structured multimodal fusion output exposing telemetry for RQ2/RQ3 audits."""

    fused: torch.Tensor
    attn_cm: torch.Tensor | None
    attn_mc: torch.Tensor | None
    gate_g: torch.Tensor | None
    z_clin: torch.Tensor | None
    z_mol: torch.Tensor | None


class PeriodicLinearTokenizer(nn.Module):
    """Per-feature tokenizer for `[x_scaled, is_missing]` supporting PLR vs Linear+SiLU (UD08)."""

    def __init__(
        self,
        n_features: int,
        d_model: int,
        *,
        mode: Literal["plr", "linear"] = "plr",
        n_freqs: int = 8,
        sigma_init: float = 0.5,
    ) -> None:
        super().__init__()
        self.n_features = n_features
        self.d_model = d_model
        self.mode = mode
        if mode == "plr":
            self.freqs = nn.Parameter(torch.randn(n_features, n_freqs) * sigma_init)
            in_dim = 2 + 2 * n_freqs
        else:
            self.freqs = None
            in_dim = 2
        self.proj = nn.Parameter(torch.randn(n_features, in_dim, d_model) * (1.0 / math.sqrt(in_dim)))
        self.bias = nn.Parameter(torch.zeros(n_features, d_model))
        self.res_proj = nn.Parameter(torch.randn(n_features, 2, d_model) * (1.0 / math.sqrt(2.0)))
        self.act = nn.SiLU()
        self.norm = nn.LayerNorm(d_model)

    def forward(self, values: torch.Tensor, missing_flags: torch.Tensor) -> torch.Tensor:
        """Encode `(B, F)` numeric values & missing flags -> `(B, F, d_model)` tokens."""
        raw_pair = torch.stack([values, missing_flags], dim=-1)  # (B, F, 2)
        if self.mode == "plr" and self.freqs is not None:
            angles = 2.0 * math.pi * values.unsqueeze(-1) * self.freqs.unsqueeze(0)
            feats = torch.cat([raw_pair, torch.sin(angles), torch.cos(angles)], dim=-1)
        else:
            feats = raw_pair
        projected = torch.einsum("bfi,fid->bfd", feats, self.proj) + self.bias.unsqueeze(0)
        residual = torch.einsum("bfi,fid->bfd", raw_pair, self.res_proj)
        return self.norm(self.act(projected) + residual)


class CategoricalEmbeddingBank(nn.Module):
    """Entity embedding lookup bank for discrete clinical/molecular columns with <MISSING>=0, <UNK>=1."""

    def __init__(self, vocab_sizes: Sequence[int], d_model: int) -> None:
        super().__init__()
        self.embeddings = nn.ModuleList([nn.Embedding(int(v), d_model) for v in vocab_sizes])
        self.col_bias = nn.Parameter(torch.randn(len(vocab_sizes), d_model) * 0.02)

    def forward(self, cat_ids: torch.Tensor) -> torch.Tensor:
        if len(self.embeddings) == 0:
            return torch.empty(cat_ids.size(0), 0, self.col_bias.size(-1), device=cat_ids.device)
        toks = [emb(cat_ids[:, j]) for j, emb in enumerate(self.embeddings)]
        return torch.stack(toks, dim=1) + self.col_bias.unsqueeze(0)


class OmicsBottleneckEncoder(nn.Module):
    """Regularized MLP compressing D_omics (4,096) -> K_om semantic tokens with missing-block mask."""

    def __init__(
        self,
        in_dim: int,
        d_model: int,
        *,
        hidden_dim: int = 256,
        n_tokens: int = 4,
        in_dropout: float = 0.5,
        hidden_dropout: float = 0.4,
        missing_policy: Literal["mask_key", "learnable_token"] = "mask_key",
    ) -> None:
        super().__init__()
        self.n_tokens = n_tokens
        self.d_model = d_model
        self.missing_policy = missing_policy
        self.net = nn.Sequential(
            nn.Dropout(in_dropout),
            nn.Linear(in_dim, hidden_dim),
            nn.LayerNorm(hidden_dim),
            nn.SiLU(),
            nn.Dropout(hidden_dropout),
            nn.Linear(hidden_dim, n_tokens * d_model),
        )
        self.norm = nn.LayerNorm(d_model)
        self.modality_pos = nn.Parameter(torch.randn(1, n_tokens, d_model) * 0.02)
        self.missing_block_tokens = nn.Parameter(torch.randn(1, n_tokens, d_model) * 0.02)

    def forward(self, x: torch.Tensor, block_mask: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Return `(tokens: (B, K, d_model), key_padding_mask: (B, K) bool True=ignore)`."""
        bsz = x.size(0)
        z = self.norm(self.net(x).view(bsz, self.n_tokens, self.d_model)) + self.modality_pos
        present = (block_mask > 0.5).view(bsz, 1, 1)
        if self.missing_policy == "learnable_token":
            tokens = torch.where(present, z, self.missing_block_tokens.expand(bsz, -1, -1))
            pad_mask = torch.zeros(bsz, self.n_tokens, dtype=torch.bool, device=x.device)
        else:
            tokens = z * present.to(z.dtype)
            # True in PyTorch key_padding_mask ignores attention position (-inf logit)
            pad_mask = ~present.squeeze(-1).expand(-1, self.n_tokens)
        return tokens, pad_mask


class BidirectionalCrossAttentionFusion(nn.Module):
    """Bidirectional C<->M multi-head cross-attention, attention pooling, & sigmoid modality gate."""

    def __init__(
        self,
        d_model: int = 64,
        n_heads: int = 4,
        dropout: float = 0.2,
        *,
        use_intra_self_attn: bool = False,
        use_gate: bool = True,
    ) -> None:
        super().__init__()
        self.use_intra_self_attn = use_intra_self_attn
        self.use_gate = use_gate
        if use_intra_self_attn:
            self.self_c = nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)
            self.self_m = nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)
            self.norm_sc = nn.LayerNorm(d_model)
            self.norm_sm = nn.LayerNorm(d_model)

        self.cross_cm = nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)
        self.cross_mc = nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)
        self.norm_c = nn.LayerNorm(d_model)
        self.norm_m = nn.LayerNorm(d_model)
        self.ffn_c = nn.Sequential(nn.Linear(d_model, 2 * d_model), nn.SiLU(), nn.Dropout(dropout), nn.Linear(2 * d_model, d_model))
        self.ffn_m = nn.Sequential(nn.Linear(d_model, 2 * d_model), nn.SiLU(), nn.Dropout(dropout), nn.Linear(2 * d_model, d_model))
        self.norm_fc = nn.LayerNorm(d_model)
        self.norm_fm = nn.LayerNorm(d_model)

        self.pool_c = nn.Linear(d_model, 1)
        self.pool_m = nn.Linear(d_model, 1)
        self.gate_proj = nn.Sequential(nn.Linear(2 * d_model, d_model), nn.Sigmoid())
        self.fuse_proj = nn.Sequential(
            nn.Linear(2 * d_model, d_model),
            nn.SiLU(),
            nn.Dropout(dropout),
        )
        self.norm_fused = nn.LayerNorm(d_model)

    def _safe_mha(
        self,
        mha: nn.MultiheadAttention,
        query: torch.Tensor,
        key: torch.Tensor,
        val: torch.Tensor,
        key_pad_mask: torch.Tensor | None,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        if key_pad_mask is not None and torch.all(key_pad_mask, dim=1).any():
            # Avoid softmax NaN when an entire sample block is masked by unmasking token 0 cleanly on zero vectors
            safe_mask = key_pad_mask.clone()
            all_masked = torch.all(safe_mask, dim=1)
            safe_mask[all_masked, 0] = False
            key_pad_mask = safe_mask
        return mha(query, key, val, key_padding_mask=key_pad_mask, need_weights=True, average_attn_weights=True)

    def _attn_pool(self, seq: torch.Tensor, scorer: nn.Linear, pad_mask: torch.Tensor | None = None) -> torch.Tensor:
        logits = scorer(seq).squeeze(-1)
        if pad_mask is not None:
            all_masked = torch.all(pad_mask, dim=1)
            safe_mask = pad_mask.clone()
            safe_mask[all_masked, 0] = False
            logits = logits.masked_fill(safe_mask, -1e9)
        w = torch.softmax(logits, dim=-1).unsqueeze(-1)
        return torch.sum(w * seq, dim=1)

    def forward(
        self,
        h_c: torch.Tensor,
        h_m: torch.Tensor,
        *,
        m_pad_mask: torch.Tensor | None = None,
    ) -> FusionOutputs:
        if self.use_intra_self_attn:
            sc_out, _ = self.self_c(h_c, h_c, h_c, need_weights=False)
            sm_out, _ = self._safe_mha(self.self_m, h_m, h_m, h_m, m_pad_mask)
            h_c = self.norm_sc(h_c + sc_out)
            h_m = self.norm_sm(h_m + sm_out)

        cm_out, attn_cm = self._safe_mha(self.cross_cm, h_c, h_m, h_m, m_pad_mask)
        mc_out, attn_mc = self.cross_mc(h_m, h_c, h_c, need_weights=True, average_attn_weights=True)
        z_seq_c = self.norm_c(h_c + cm_out)
        z_seq_m = self.norm_m(h_m + mc_out)
        z_seq_c = self.norm_fc(z_seq_c + self.ffn_c(z_seq_c))
        z_seq_m = self.norm_fm(z_seq_m + self.ffn_m(z_seq_m))

        z_c = self._attn_pool(z_seq_c, self.pool_c)
        z_m = self._attn_pool(z_seq_m, self.pool_m, m_pad_mask)

        if self.use_gate:
            g = self.gate_proj(torch.cat([z_c, z_m], dim=-1))
            z_gated = g * z_c + (1.0 - g) * z_m
        else:
            g = torch.full_like(z_c, 0.5)
            z_gated = 0.5 * (z_c + z_m)

        inter = self.fuse_proj(torch.cat([z_c * z_m, z_gated], dim=-1))
        fused = self.norm_fused(z_gated + inter)
        return FusionOutputs(
            fused=fused,
            attn_cm=attn_cm,
            attn_mc=attn_mc,
            gate_g=g,
            z_clin=z_c,
            z_mol=z_m,
        )
