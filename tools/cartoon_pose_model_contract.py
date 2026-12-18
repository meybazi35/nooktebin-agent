"""Shared compatibility contract for the custom 15-landmark cartoon-pose model."""
from __future__ import annotations
import hashlib,json
from pathlib import Path

CANONICAL_LANDMARKS=("head_center","neck","shoulder_left","elbow_left","wrist_left",
 "shoulder_right","elbow_right","wrist_right","hip_center","hip_left","knee_left",
 "ankle_left","hip_right","knee_right","ankle_right")
FLIP_IDX=(0,1,5,6,7,2,3,4,8,12,13,14,9,10,11)

def file_sha256(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):digest.update(chunk)
    return digest.hexdigest()

def validate_contract(path,weights_path=None):
    path=Path(path);errors=[]
    if not path.is_file():return {"valid":False,"errors":[f"contract file missing: {path}"]}
    try: data=json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:return {"valid":False,"errors":[f"invalid contract JSON: {exc}"]}
    if data.get("keypoint_names")!=list(CANONICAL_LANDMARKS):errors.append("keypoint_names do not exactly match canonical order")
    if data.get("flip_idx")!=list(FLIP_IDX):errors.append("flip_idx does not match canonical left/right mapping")
    if data.get("kpt_shape")!=[15,3]:errors.append("kpt_shape must be [15, 3]")
    if data.get("bbox_format")!="xywh_normalized":errors.append("bbox_format must be xywh_normalized")
    declared_hash=data.get("checkpoint_sha256")
    if not isinstance(declared_hash,str) or len(declared_hash)!=64 or any(ch not in "0123456789abcdef" for ch in declared_hash.lower()):errors.append("checkpoint_sha256 must be a 64-character hexadecimal digest")
    if weights_path is not None and Path(weights_path).is_file() and declared_hash.lower()!=file_sha256(weights_path):errors.append("checkpoint SHA-256 does not match the supplied weights file")
    declaration=str(data.get("declaration","")).strip()
    if len(declaration)<20:errors.append("contract must include a meaningful provenance declaration")
    return {"valid":not errors,"errors":errors,"contract_sha256":file_sha256(path),
            "compatibility_basis":"external_contract_declaration_not_weight_tensor_inspection"}
