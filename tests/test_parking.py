"""用標準函式庫測試，不連線、不操作實體板子。"""
import ast
import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
from src.records import parse_line, save_records, summarize

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "esp32"
FLOW = json.loads((ROOT / "node-red/flow.json").read_text(encoding="utf-8"))
CONFIG = ast.parse((BOARD / "wifi_config.example.py").read_text(encoding="utf-8"))


class TestParking(unittest.TestCase):
    def test_samples(self):
        lines = (ROOT / "docs/sample.jsonl").read_text(encoding="utf-8").splitlines()
        rows = [parse_line("已執行發布： b'topic' " + line) for line in lines]
        self.assertEqual(summarize(rows), (3, 4, 12))
        self.assertEqual(summarize(rows[-1:]), (0, None, None))
        with tempfile.TemporaryDirectory() as folder:
            saved = save_records(rows, Path(folder) / "data" / "sample")
            self.assertEqual(json.loads(saved.read_text(encoding="utf-8")), rows)

    def test_invalid(self):
        for line in ["", "bad", "{", "{}", '{"status":1}',
                     '{"status":"已停車","available":0,"warning":"危險","distance":"x"}']:
            self.assertIsNone(parse_line(line))

    def test_topic(self):
        config = {n.targets[0].id: n.value.value for n in CONFIG.body
                  if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)}
        self.assertEqual(config["ssid"], "")
        self.assertEqual(config["password"], "")
        sub = next(n for n in FLOW if n["type"] == "mqtt in")
        broker = next(n for n in FLOW if n["id"] == sub["broker"])
        self.assertEqual(broker["broker"], config["broker_addr"])
        self.assertEqual(int(broker["port"]), config["broker_port"])
        self.assertEqual(sub["topic"][:-1] + "status", config["topic"].decode())

    def test_retry(self):
        # 只載入遞迴函式，避免觸發實際網路初始化。
        node = next(n for n in CONFIG.body if getattr(n, "name", "") == "retry_delay")
        scope = {}
        exec(compile(ast.Module(body=[node], type_ignores=[]), "retry", "exec"), scope)
        self.assertEqual([scope["retry_delay"](i) for i in (1, 2, 3)], [2, 4, 8])

    def test_board(self):
        # 每次迴圈依序讀取車位和牆面，脈波時間為公分數乘 58。
        pairs = [(15, 11), (14, 10), (10, 8), (10, 6), (10, 5), (-1, -1)]
        pulses = [d * 58 for pair in pairs for d in pair]
        machine = Mock()
        machine.time_pulse_us.side_effect = pulses + [OSError(), OSError(), StopIteration()]
        pins = {n: Mock() for n in (16, 17, 22, 23, 18, 19, 21, 4)}
        machine.Pin.side_effect = lambda n, mode=None: pins[n]
        rows, lights, tones, waits = [], [], [], []
        def update(d1, data):
            rows.append(data)
            lights.append(tuple(pins[n].value.call_args.args[0] for n in (18, 19, 21)))
            tones.append(machine.PWM.return_value.duty.call_args.args[0])
        modules = {"machine": machine, "wifi_config": SimpleNamespace(update=update),
                   "time": SimpleNamespace(sleep=waits.append, sleep_us=lambda t: None)}
        with patch.dict(sys.modules, modules):
            program = runpy.run_path(str(BOARD / "main.py"))
            with self.assertRaises(StopIteration):
                program["main"]()
        self.assertEqual([r["available"] for r in rows], [1, 0, 0, 0, 0, "-", "-"])
        self.assertEqual(lights[:3], [(0,1,0), (1,0,0), (0,0,1)])
        self.assertEqual(lights[-1], (0,0,0))
        self.assertEqual([r["warning"] for r in rows],
                         ["安全"] + ["注意距離"] * 3 + ["危險"] + ["無有效資料"] * 2)
        self.assertEqual(tones, [1023] * 4 + [512, 1023, 1023])
        self.assertEqual([w for w in waits if w != 0.07], [0.1,0.6,0.1,0.3,0.1,0.1])
        for row in rows:
            self.assertEqual(parse_line(json.dumps(row)), row)
