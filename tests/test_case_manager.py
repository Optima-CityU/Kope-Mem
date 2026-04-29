"""Case 轨单元测试。"""

import json
import shutil
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from skills.opt_memory.case_manager import (
    append,
    validate,
    list_cases,
    rebuild_chain,
)


def test_validate_valid_case():
    """校验一个合法 Case。"""
    data = {
        "schema_version": "0.2.0",
        "case_id": "case_LeakyReLU_sess_20260427_01_1",
        "kernel": {
            "name": "LeakyReLU",
            "category": "activation",
            "compute_type": "memory_bound",
        },
        "thought": {
            "id": "leaky_core_partitioning",
            "title": "LeakyReLU 核心分核优化",
            "description": "使用全部 40 个核均匀分配数据",
            "reason": "原始实现仅用 16 核，并行度不足",
            "opt_layer": "core_partition",
            "target_bottleneck": "pipeline_bound",
            "apply_scenario": "performance",
            "apply_stage": "optimization",
        },
        "scene": {
            "shape_signature": "N=1048576",
            "dtype": "float32",
        },
        "effect": {
            "label": "effective",
            "confidence": 0.9,
            "thought_match": "high",
            "step_improvement": 1.25,
        },
        "chain": {
            "session_id": "sess_LeakyReLU_20260427_01",
            "step_index": 1,
            "prev_thought_id": "baseline",
            "prev_case_id": None,
            "full_sequence_hint": ["baseline", "leaky_core_partitioning"],
        },
        "runtime": {
            "device": "Ascend910B",
            "agent": "kope",
            "iteration": 1,
            "dsl_before": "",
            "dsl_after": "",
            "profiling_path": "",
            "created_at": "2026-04-27T10:00:00Z",
        },
    }
    errors = validate(data)
    assert errors == [], f"Should pass validation but got: {errors}"


def test_validate_invalid_case():
    """校验一个非法 Case（缺少必填字段）。"""
    data = {"case_id": "missing_required"}
    errors = validate(data)
    assert len(errors) > 0


def test_append_and_list():
    """测试追加 Case 和条件查询。"""
    tmp = tempfile.mkdtemp()
    opt_memory = Path(tmp) / "opt_memory"
    opt_memory.mkdir(parents=True)

    try:
        # 追加基线（step 0）
        r0 = append(
            operator="LeakyReLU",
            thought_id="baseline",
            thought_title="基线测量",
            thought_desc="对算子进行基线 profiling，记录初始性能",
            thought_reason="建立性能基准以供后续比较",
            opt_layer="none",
            step_improvement=1.0,
            label="effective",
            session_id="sess_LeakyReLU_20260427_01",
            step_index=0,
            dtype="float32",
            shape_signature="N=1048576",
            working_dir=str(tmp),
        )
        assert "error" not in r0, r0.get("error", "")
        assert r0["case_id"].startswith("case_LeakyReLU")

        # 追加优化（step 1）
        r1 = append(
            operator="LeakyReLU",
            thought_id="leaky_core_partitioning",
            thought_title="核心分核优化",
            thought_desc="使用全部 40 个核均匀分配数据",
            thought_reason="原始实现仅用 16 核，并行度不足",
            opt_layer="core_partition",
            step_improvement=1.25,
            label="effective",
            session_id="sess_LeakyReLU_20260427_01",
            step_index=1,
            dtype="float32",
            shape_signature="N=1048576",
            working_dir=str(tmp),
        )
        assert "error" not in r1, r1.get("error", "")

        # 查询
        cases = list_cases(operator="LeakyReLU", working_dir=str(tmp))
        assert len(cases) == 2

        cases_effective = list_cases(
            operator="LeakyReLU", label="effective", working_dir=str(tmp)
        )
        assert len(cases_effective) == 2

        cases_by_thought = list_cases(
            thought_id="leaky_core_partitioning", working_dir=str(tmp)
        )
        assert len(cases_by_thought) == 1

    finally:
        shutil.rmtree(tmp)


def test_rebuild_chain():
    """测试链路重建。"""
    tmp = tempfile.mkdtemp()
    opt_memory = Path(tmp) / "opt_memory"
    opt_memory.mkdir(parents=True)

    try:
        session = "sess_ChainTest_20260427_01"

        for i in range(3):
            r = append(
                operator="ChainTest",
                thought_id=f"thought_{i}",
                thought_title=f"步骤 {i}",
                thought_desc=f"执行优化步骤 {i} 的完整描述",
                thought_reason=f"步骤 {i} 的优化原因分析",
                opt_layer="core_partition" if i > 0 else "none",
                step_improvement=1.0 + i * 0.1,
                label="effective",
                session_id=session,
                step_index=i,
                dtype="float32",
                shape_signature="N=100",
                working_dir=str(tmp),
            )
            assert "error" not in r, r.get("error", "")

        chain = rebuild_chain(session, working_dir=str(tmp))
        assert len(chain) == 3
        assert chain[0]["chain"]["step_index"] == 0
        assert chain[1]["chain"]["step_index"] == 1
        assert chain[2]["chain"]["step_index"] == 2

    finally:
        shutil.rmtree(tmp)
