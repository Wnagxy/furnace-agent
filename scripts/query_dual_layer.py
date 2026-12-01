"""Submit one question and show the outer handoff plus Hermes' final result."""
import argparse
import json
import os
from pathlib import Path
import time

import httpx

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--question")
    parser.add_argument("--retrieval-mode", choices=("combined", "wiki", "hwp"), default="combined")
    parser.add_argument("--credentials", type=Path, default=ROOT / "var/dual-layer-client.json")
    args = parser.parse_args()
    credentials = json.loads(args.credentials.read_text(encoding="utf-8"))
    question = args.question or input("请输入问题：").strip()
    if not question:
        raise SystemExit("问题不能为空")
    with httpx.Client(base_url=credentials["service_url"], headers={
        "Authorization": "Bearer " + credentials["token"]}, timeout=30, trust_env=False) as client:
        response = client.post("/analysis/tasks", json={"question": question, "retrieval_mode": args.retrieval_mode})
        response.raise_for_status()
        task_id = response.json()["task_id"]
        print("任务：" + task_id, flush=True)
        last = None
        try:
            while True:
                response = client.get("/analysis/tasks/" + task_id)
                response.raise_for_status()
                task = response.json()
                state = (task["state"], task.get("stage"))
                if state != last:
                    print("状态：" + str(state), flush=True)
                    last = state
                if task["state"] not in ("accepted", "running"):
                    break
                time.sleep(2)
        except KeyboardInterrupt:
            client.post("/analysis/tasks/" + task_id + "/cancel").raise_for_status()
            print("已请求取消任务")
            return
    output = Path(os.environ.get("BF_DATA_DIR", ROOT / "var")) / "last-dual-layer-result.json"
    output.write_text(json.dumps(task, ensure_ascii=False, indent=2), encoding="utf-8")
    brief = task.get("brief") or {}
    print("\n外层工作指导：")
    print(json.dumps({key: brief.get(key) for key in (
        "original_question", "normalized_question", "retrieval_mode", "intent", "goals", "assumptions",
        "complexity", "complexity_reason", "skills", "plan", "orchestration_degraded", "orchestration_error", "outer_usage")},
        ensure_ascii=False, indent=2))
    print("\nHermes结果：")
    print(json.dumps(task.get("result") or task.get("error"), ensure_ascii=False, indent=2))
    print("\n外层模型复核（不认证专业结论或现场可实施性）：")
    print(json.dumps(task.get("outer_review") or {"status": "not_requested"}, ensure_ascii=False, indent=2))
    print("\n已核验引用：")
    for evidence in task.get("evidence", []):
        print(evidence.get("source_ref", ""), evidence.get("locator", ""))
    print("\n完整记录：" + str(output))
    if brief.get("orchestration_degraded"):
        print("注意：外层已降级，本次不能证明外层模型连接成功。")
    if task["state"] == "failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
