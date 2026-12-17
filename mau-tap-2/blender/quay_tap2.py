# -*- coding: utf-8 -*-
"""Chạy quay tập 2: nạp bộ máy + 109 góc rồi quay theo cờ (--liet-ke | --anh | --phim | --soi ...).
blender -b --factory-startup --python-exit-code 1 -P quay_tap2.py -- --liet-ke"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dong_co_tap2 as DC
import goc_tap2_a, goc_tap2_b, goc_tap2_sua      # goc_tap2_sua: bản sửa 17/12 ghi đè góc cũ
DC.quay()
