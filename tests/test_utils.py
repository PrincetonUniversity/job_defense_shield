from job_defense_shield.utils import seconds_to_slurm_time_format
from job_defense_shield.utils import add_dividers
from job_defense_shield.utils import gpus_per_job


def test_seconds_to_slurm_time_format():
    assert seconds_to_slurm_time_format(100) == "00:01:40"
    assert seconds_to_slurm_time_format(1000) == "00:16:40"
    assert seconds_to_slurm_time_format(10000) == "02:46:40"
    assert seconds_to_slurm_time_format(100000) == "1-03:46:40"


def test_add_dividers():
    df_str = "x y\n1 1\n2 2\n3 3"
    title = "points"
    actual = add_dividers(df_str, title, pre="")
    expected = "points\n------\nx y\n------\n1 1\n2 2\n3 3\n------\n"
    assert actual == expected


def test_add_dividers_partitions():
    df_str = "x y\na 1\na 2\nb 3\nc 4"
    title = "points"
    actual = add_dividers(df_str, title, pre="", clusters=True)
    expected = "points\n------\nx y\n------\na 1\na 2\n- - - \nb 3\n- - - \nc 4\n------\n"
    assert actual == expected


def test_gpus_per_job():
    assert gpus_per_job("") == 0
    assert gpus_per_job("UNKNOWN") == 0
    assert gpus_per_job("gres/gpu=x") == 0
    assert gpus_per_job("billing=8,cpu=4,mem=16G,node=1") == 0
    # zero gpus
    assert gpus_per_job("billing=112,cpu=112,gres/gpu=0,mem=33600M,node=1") == 0
    # different orderings
    assert gpus_per_job("billing=112,cpu=112,gres/gpu=2,mem=33600M,node=1") == 2
    assert gpus_per_job("billing=112,cpu=112,mem=33600M,node=1,gres/gpu=2") == 2
    assert gpus_per_job("gres/gpu=2,billing=112,cpu=112,mem=33600M,node=1") == 2
    # large gpu values
    assert gpus_per_job("billing=112,cpu=112,gres/gpu=32,mem=33600M,node=2") == 32
    assert gpus_per_job("billing=112,cpu=112,gres/gpu=320,mem=33600M,node=80") == 320
    # types
    assert gpus_per_job("billing=1,cpu=1,gres/gpu:nvidia_geforce_rtx_2080_ti=1,node=1") == 1
    assert gpus_per_job("billing=1,cpu=1,gres/gpu:r100=1,node=1") == 1
    assert gpus_per_job("billing=1,cpu=1,gres/gpu:b200=2,node=1") == 2
    assert gpus_per_job("billing=1,cpu=1,gres/gpu:h100=4,node=1") == 4
    # overall and types
    assert gpus_per_job("billing=1,cpu=1,gres/gpu=6,gres/gpu:r100=2,gres/gpu:b100=4,node=1") == 6
    # no overall, multiple types
    assert gpus_per_job("billing=1,cpu=1,gres/gpu:r100=2,gres/gpu:b100=4,node=1") == 6
