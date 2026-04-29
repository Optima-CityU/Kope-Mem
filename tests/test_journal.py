"""Journal 轨单元测试。"""

import shutil
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from skills.opt_memory.journal import add, show


def test_add_and_show():
    tmp = tempfile.mkdtemp()
    opt_memory = Path(tmp) / "opt_memory"
    opt_memory.mkdir(parents=True)

    try:
        # 追加一条 Journal
        result = add(
            operator="LeakyReLU",
            iteration=1,
            strategy="核心分核优化",
            change="扩展至 40 核均匀分配",
            tflops=50.0,
            utilization=78,
            status="pass",
            insight="核利用率从 40% 提升至 90%",
            working_dir=str(tmp),
        )
        assert "path" in result
        assert Path(result["path"]).exists()

        # 追加第二条
        add(
            operator="LeakyReLU",
            iteration=2,
            strategy="向量化",
            change="添加 vec 指令",
            tflops=62.0,
            utilization=88,
            status="pass",
            insight="向量化进一步提升",
            working_dir=str(tmp),
        )

        # 显示
        result_show = show(operator="LeakyReLU", latest=2, working_dir=str(tmp))
        assert len(result_show["entries"]) == 2
        assert "核心分核优化" in result_show["entries"][1]
        assert "向量化" in result_show["entries"][0]

    finally:
        shutil.rmtree(tmp)


def test_show_empty():
    tmp = tempfile.mkdtemp()
    try:
        result = show(operator="Nonexistent", working_dir=str(tmp))
        assert result["entries"] == []
        assert "error" in result
    finally:
        shutil.rmtree(tmp)
