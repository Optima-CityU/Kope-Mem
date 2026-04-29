"""Baseline 管理单元测试。"""

import shutil
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from skills.opt_memory.baseline import add, show, compare


def test_add_and_show():
    tmp = tempfile.mkdtemp()
    try:
        add(operator="TestOp", tflops=30.0, utilization=47, working_dir=str(tmp))
        add(operator="TestOp", tflops=42.0, utilization=66, working_dir=str(tmp))

        result = show(operator="TestOp", working_dir=str(tmp))
        assert len(result["entries"]) >= 2
        assert result["operator"] == "TestOp"

    finally:
        shutil.rmtree(tmp)


def test_compare():
    tmp = tempfile.mkdtemp()
    try:
        add(operator="TestOp", tflops=30.0, utilization=47, working_dir=str(tmp))
        add(operator="TestOp", tflops=42.0, utilization=66, working_dir=str(tmp))

        result = compare(operator="TestOp", working_dir=str(tmp))
        assert abs(result["delta"]["tflops"] - 12.0) < 0.01
        assert abs(result["delta"]["utilization"] - 19.0) < 0.01

    finally:
        shutil.rmtree(tmp)
