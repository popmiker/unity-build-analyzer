import os
import sys
import json
from datetime import datetime

def read_app_info(data_dir):
    path=os.path.join(data_dir,"app.info")
    info={"company":"未知","product":"未知"}
    if not os.path.exists(path):
        return info
    with open(path,"r",encoding="utf-8",errors="ignore" )as f:
        lines=[line.strip() for line in f if line.strip()]
    if len(lines) >=1:
        info["company"]=lines[0]
    if len(lines)>=2:
        info["product"]=lines[1]
    return info

def read_app_info(data_dir):
    path = os.path.join(data_dir, "app.info")
    info = {"company": "未知", "product": "未知"}
    if not os.path.exists(path):
        return info
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = [line.strip() for line in f if line.strip()]
    if len(lines) >= 1:
        info["company"] = lines[0]
    if len(lines) >= 2:
        info["product"] = lines[1]
    return info

def read_assemblies(data_dir):
    """读取 ScriptingAssemblies.json，统计引擎模块和第三方插件。"""
    path = os.path.join(data_dir, "ScriptingAssemblies.json")
    result = {"engine_modules": [], "plugins": [], "custom_scripts": []}
    if not os.path.exists(path):
        return result
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        data = json.load(f)
    names = data.get("names", [])

    # 我们关心的高阶功能插件（出现就算命中）
    plugin_keywords = [
        "Cinemachine", "TextMeshPro", "AI.Navigation",
        "VisualScripting", "Timeline", "ARModule", "VRModule",
    ]
    for name in names:
        if name == "Assembly-CSharp.dll" or name == "Assembly-CSharp-firstpass.dll":
            result["custom_scripts"].append(name)          # 你自己写的代码
        elif any(kw.lower() in name.lower() for kw in plugin_keywords):
            result["plugins"].append(name)                 # 用到的功能插件
        elif name.startswith("UnityEngine."):
            result["engine_modules"].append(name)          # 引擎自带模块
    return result

def scan_managed(data_dir):
    """扫描 Managed 目录，统计程序集数量和总大小。"""
    managed = os.path.join(data_dir, "Managed")
    dlls = []
    if os.path.isdir(managed):
        for name in os.listdir(managed):
            if name.lower().endswith(".dll"):
                size = os.path.getsize(os.path.join(managed, name))
                dlls.append({"name": name, "bytes": size})
    dlls.sort(key=lambda x: x["bytes"], reverse=True)
    return dlls

def scan_resources(data_dir):
    """扫描根目录下的资源文件，按体积从大到小排序。"""
    resources = []
    for name in os.listdir(data_dir):
        if name.lower().endswith((".assets", ".ress", ".resource")) or ".resS" in name:
            path = os.path.join(data_dir, name)
            if os.path.isfile(path):
                resources.append({"name": name, "bytes": os.path.getsize(path)})
    resources.sort(key=lambda x: x["bytes"], reverse=True)
    return resources

def human_size(num_bytes):
    """把字节数格式化成人类可读的大小，例如 12.5 MB。"""
    size = float(num_bytes)
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"

def evaluate(report):
    """
    「评测」环节：模拟 GameBench 的思路，
    检查构建产物是否完整、是否有明显异常，给出一个可解释的评分。
    """
    checks = []

    # 检查 1：必备文件是否齐全
    required = ["app.info", "boot.config", "ScriptingAssemblies.json"]
    missing = [f for f in required if not os.path.exists(os.path.join(report["data_dir"], f))]
    checks.append({
        "item": "必备配置文件完整",
        "passed": len(missing) == 0,
        "detail": "全部存在" if not missing else f"缺失: {', '.join(missing)}",
    })

    # 检查 2：是否包含自定义脚本（说明不是空壳项目）
    checks.append({
        "item": "包含自定义代码程序集",
        "passed": len(report["assemblies"]["custom_scripts"]) > 0,
        "detail": ", ".join(report["assemblies"]["custom_scripts"]) or "未发现",
    })

    # 检查 3：是否使用了可视化/导航等进阶插件
    checks.append({
        "item": "使用进阶功能插件",
        "passed": len(report["assemblies"]["plugins"]) > 0,
        "detail": f"命中 {len(report['assemblies']['plugins'])} 个" if report["assemblies"]["plugins"] else "无",
    })

    # 检查 4：资源体积是否有异常大的单文件（> 100 MB）
    big_files = [r["name"] for r in report["resources"] if r["bytes"] > 100 * 1024 * 1024]
    checks.append({
        "item": "无超大资源文件（>100MB）",
        "passed": len(big_files) == 0,
        "detail": "正常" if not big_files else f"偏大: {', '.join(big_files[:3])}",
    })

    # 评分：4 项各 25 分
    score = sum(25 for c in checks if c["passed"])
    return {"checks": checks, "score": score}


def main():
    # 从命令行读取目录路径；如果没给，就报错提示
    if len(sys.argv) < 2:
        print("用法: python analyze.py <Data目录路径>")
        print("例如: python analyze.py \"E:/yy/project/大作业/term-Paper_Data\"")
        sys.exit(1)

    data_dir = sys.argv[1]
    if not os.path.isdir(data_dir):
        print(f"错误: 目录不存在 -> {data_dir}")
        sys.exit(1)

    # 组装报告：把各个函数的结果放进去
    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "data_dir": data_dir,
        "app": read_app_info(data_dir),
        "assemblies": read_assemblies(data_dir),
        "managed": scan_managed(data_dir),
        "resources": scan_resources(data_dir),
    }
    report["evaluation"] = evaluate(report)   # 评测分数

    # 在终端打印一份人类可读的摘要
    print("=" * 56)
    print("Unity 构建产物评测报告")
    print("=" * 56)
    print(f"生成时间 : {report['generated_at']}")
    print(f"产品     : {report['app']['product']}  (公司: {report['app']['company']})")
    print(f"分析目录 : {data_dir}")
    print("-" * 56)
    print("自定义代码 :", ", ".join(report["assemblies"]["custom_scripts"]) or "无")
    print("进阶插件   :", ", ".join(report["assemblies"]["plugins"]) or "无")
    print(f"引擎模块   : {len(report['assemblies']['engine_modules'])} 个")
    print(f"程序集总数 : {len(report['managed'])} 个")
    print(f"资源文件   : {len(report['resources'])} 个, "
          f"总计 {human_size(sum(r['bytes'] for r in report['resources']))}")
    print("-" * 56)
    print("评测结果:")
    for c in report["evaluation"]["checks"]:
        mark = "通过" if c["passed"] else "未通过"
        print(f"  [{mark}] {c['item']} — {c['detail']}")
    print(f"\n综合评分 : {report['evaluation']['score']} / 100")
    print("=" * 56)

    # 同时把完整报告写成 JSON 文件，方便存档和对比
    with open("report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("完整报告已保存到 report.json")


# Python 程序的固定写法：只有直接运行本文件时才执行 main()
if __name__ == "__main__":
    main()

