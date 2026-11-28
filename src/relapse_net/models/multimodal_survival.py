"""Unified Tier 3-5 Multimodal & Unimodal Survival Neural Network (STEP-025)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Sequence

import torch
import torch.nn as nn

from .encoders import (
    BidirectionalCrossAttentionFusion,
    CategoricalEmbeddingBank,
    FusionOutputs,
    OmicsBottleneckEncoder,
    PeriodicLinearTokenizer,
)


@dataclass(frozen=True)
class ModelOutput:
    """Standardized model prediction bundle across CoxPH, LogisticHazard, & DeepHit."""

    logits: torch.Tensor
    fusion: FusionOutputs


class MultimodalSurvivalNet(nn.Module):
    """Unified backbone supporting Tier 3 (Unimodal), Tier 4 (Early/Late), and Tier 5 (CrossAttn+Gate)."""

    def __init__(
        self,
        *,
        clin_cat_vocab_sizes: Sequence[int],
        mol_cat_vocab_sizes: Sequence[int],
        n_clin_num: int = 5,
        n_mol_num: int = 1,
        mrna_dim: int = 4096,
        cna_dim: int = 4096,
        d_model: int = 64,
        n_heads: int = 4,
        omics_hidden_dim: int = 256,
        n_omics_tokens: int = 4,
        tokenizer_mode: Literal["plr", "linear"] = "plr",
        missing_policy: Literal["mask_key", "learnable_token"] = "mask_key",
        architecture_mode: Literal[
            "clinical_only",
            "molecular_only",
            "early_concat",
            "late_fusion",
            "cross_attn_gated",
            "cross_attn_nogate",
        ] = "cross_attn_gated",
        out_dim: int = 1,
        omics_in_dropout: float = 0.5,
        omics_hidden_dropout: float = 0.4,
        attn_dropout: float = 0.2,
        head_dropout: float = 0.3,
        use_intra_self_attn: bool = False,
    ) -> None:
        super().__init__()
        self.n_clin_num = n_clin_num
        self.n_mol_num = n_mol_num
        self.n_clin_cat = len(clin_cat_vocab_sizes)
        self.n_mol_cat = len(mol_cat_vocab_sizes)
        self.architecture_mode = architecture_mode
        self.out_dim = out_dim

        # Modality A (Clinical)
        self.clin_num_tok = PeriodicLinearTokenizer(n_clin_num, d_model, mode=tokenizer_mode)
        self.clin_cat_emb = CategoricalEmbeddingBank(clin_cat_vocab_sizes, d_model)

        # Modality B (Molecular)
        self.mol_num_tok = PeriodicLinearTokenizer(n_mol_num, d_model, mode=tokenizer_mode)
        self.mol_cat_emb = CategoricalEmbeddingBank(mol_cat_vocab_sizes, d_model)
        self.mrna_enc = OmicsBottleneckEncoder(
            mrna_dim,
            d_model,
            hidden_dim=omics_hidden_dim,
            n_tokens=n_omics_tokens,
            in_dropout=omics_in_dropout,
            hidden_dropout=omics_hidden_dropout,
            missing_policy=missing_policy,
        )
        self.cna_enc = OmicsBottleneckEncoder(
            cna_dim,
            d_model,
            hidden_dim=omics_hidden_dim,
            n_tokens=n_omics_tokens,
            in_dropout=omics_in_dropout,
            hidden_dropout=omics_hidden_dropout,
            missing_policy=missing_policy,
        )

        # Unimodal / Naive Fusion / Cross-Attention modules
        clin_tok_count = n_clin_num + self.n_clin_cat
        mol_tok_count = n_mol_num + self.n_mol_cat + 2 * n_omics_tokens

        def _mlp_head(in_d: int, out_d: int) -> nn.Sequential:
            return nn.Sequential(
                nn.LayerNorm(in_d),
                nn.Linear(in_d, d_model),
                nn.SiLU(),
                nn.Dropout(head_dropout),
                nn.Linear(d_model, out_d),
            )

        if architecture_mode == "clinical_only":
            self.uni_c_attn = nn.MultiheadAttention(d_model, n_heads, dropout=attn_dropout, batch_first=True)
            self.head = _mlp_head(d_model, out_dim)
        elif architecture_mode == "molecular_only":
            self.uni_m_attn = nn.MultiheadAttention(d_model, n_heads, dropout=attn_dropout, batch_first=True)
            self.head = _mlp_head(d_model, out_dim)
        elif architecture_mode == "early_concat":
            self.early_mlp = nn.Sequential(
                nn.Linear((clin_tok_count + mol_tok_count) * d_model, 2 * d_model),
                nn.LayerNorm(2 * d_model),
                nn.SiLU(),
                nn.Dropout(head_dropout),
                nn.Linear(2 * d_model, d_model),
            )
            self.head = _mlp_head(d_model, out_dim)
        elif architecture_mode == "late_fusion":
            self.head_c = _mlp_head(d_model, out_dim)
            self.head_m = _mlp_head(d_model, out_dim)
            self.late_alpha = nn.Parameter(torch.tensor(0.0))
        else:
            self.fusion = BidirectionalCrossAttentionFusion(
                d_model=d_model,
                n_heads=n_heads,
                dropout=attn_dropout,
                use_intra_self_attn=use_intra_self_attn,
                use_gate=(architecture_mode == "cross_attn_gated"),
            )
            self.head = _mlp_head(d_model, out_dim)

    def encode_clinical(self, numeric: torch.Tensor, missing_flags: torch.Tensor, categorical_ids: torch.Tensor) -> torch.Tensor:
        c_num = self.clin_num_tok(numeric[:, : self.n_clin_num], missing_flags[:, : self.n_clin_num])
        c_cat = self.clin_cat_emb(categorical_ids[:, : self.n_clin_cat])
        return torch.cat([c_num, c_cat], dim=1)

    def encode_molecular(
        self,
        numeric: torch.Tensor,
        missing_flags: torch.Tensor,
        categorical_ids: torch.Tensor,
        mrna: torch.Tensor,
        cna: torch.Tensor,
        mrna_mask: torch.Tensor,
        cna_mask: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        m_num = self.mol_num_tok(numeric[:, self.n_clin_num :], missing_flags[:, self.n_clin_num :])
        m_cat = self.mol_cat_emb(categorical_ids[:, self.n_clin_cat :])
        z_rna, rna_pad = self.mrna_enc(mrna, mrna_mask)
        z_cna, cna_pad = self.cna_enc(cna, cna_mask)

        struct_pad = torch.zeros(numeric.size(0), m_num.size(1) + m_cat.size(1), dtype=torch.bool, device=numeric.device)
        m_pad_mask = torch.cat([struct_pad, rna_pad, cna_pad], dim=1)
        h_m = torch.cat([m_num, m_cat, z_rna, z_cna], dim=1)
        return h_m, m_pad_mask

    def forward(
        self,
        numeric: torch.Tensor,
        missing_flags: torch.Tensor,
        categorical_ids: torch.Tensor,
        mrna: torch.Tensor,
        cna: torch.Tensor,
        mrna_mask: torch.Tensor,
        cna_mask: torch.Tensor,
    ) -> ModelOutput:
        h_c = self.encode_clinical(numeric, missing_flags, categorical_ids)

        if self.architecture_mode == "clinical_only":
            out_c, _ = self.uni_c_attn(h_c, h_c, h_c, need_weights=False)
            z_c = (h_c + out_c).mean(dim=1)
            logits = self.head(z_c)
            return ModelOutput(logits=logits, fusion=FusionOutputs(z_c, None, None, None, z_c, None))

        h_m, m_pad_mask = self.encode_molecular(numeric, missing_flags, categorical_ids, mrna, cna, mrna_mask, cna_mask)

        if self.architecture_mode == "molecular_only":
            out_m, _ = self.uni_m_attn(h_m, h_m, h_m, key_padding_mask=m_pad_mask, need_weights=False)
            z_m = (h_m + out_m).mean(dim=1)
            logits = self.head(z_m)
            return ModelOutput(logits=logits, fusion=FusionOutputs(z_m, None, None, None, None, z_m))

        if self.architecture_mode == "early_concat":
            z_c = h_c.mean(dim=1)
            z_m = h_m.mean(dim=1)
            flat = torch.cat([h_c.flatten(1), h_m.flatten(1)], dim=1)
            fused = self.early_mlp(flat)
            logits = self.head(fused)
            return ModelOutput(logits=logits, fusion=FusionOutputs(fused, None, None, None, z_c, z_m))

        if self.architecture_mode == "late_fusion":
            z_c = h_c.mean(dim=1)
            z_m = h_m.mean(dim=1)
            w_c = torch.sigmoid(self.late_alpha)
            logits = w_c * self.head_c(z_c) + (1.0 - w_c) * self.head_m(z_m)
            return ModelOutput(logits=logits, fusion=FusionOutputs(w_c * z_c + (1.0 - w_c) * z_m, None, None, w_c.expand(z_c.size(0), 1), z_c, z_m))

        f_out = self.fusion(h_c, h_m, m_pad_mask=m_pad_mask)
        logits = self.head(f_out.fused)
        return ModelOutput(logits=logits, fusion=f_out)


def compute_branch_gradient_ratio(model: MultimodalSurvivalNet) -> float:
    """Compute ||grad_Clinical||_2 / ||grad_Molecular||_2 after backward() for RQ2 audits."""
    clin_params = [*model.clin_num_tok.parameters(), *model.clin_cat_emb.parameters()]
    mol_params = [
        *model.mol_num_tok.parameters(),
        *model.mol_cat_emb.parameters(),
        *model.mrna_enc.parameters(),
        *model.cna_enc.parameters(),
    ]
    g_c = sum(float(p.grad.detach().pow(2).sum().item()) for p in clin_params if p.grad is not None) ** 0.5
    g_m = sum(float(p.grad.detach().pow(2).sum().item()) for p in mol_params if p.grad is not None) ** 0.5
    return g_c / max(g_m, 1e-12)
