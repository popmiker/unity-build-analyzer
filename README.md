# Unity 构建产物自动分析器

用 Python 解析 Unity 打包目录，输出一份评测报告；用 Docker 封装运行环境，一条命令即可在任意机器上复现结果。分析对象是本人的 Unity 冒险战斗 Demo。

## 功能

- 读取 `app.info`、`ScriptingAssemblies.json` 和 `Managed/` 目录，输出产品信息、自定义代码、所用插件、引擎模块和资源体积
- 四项完整性检查，每项 25 分，总分 100
- 输出终端摘要与 `report.json`

## 运行

```bash
docker build -t unity-analyzer .
docker run --rm \
  -v "<构建目录>:/data:ro" \
  -v "<输出目录>:/app/out" \
  unity-analyzer /data/<Data目录> /app/out/report.json
```

## 输出示例

```
========================================================
Unity 构建产物评测报告
========================================================
产品     : term-Paper  (公司: DefaultCompany)
自定义代码 : Assembly-CSharp.dll
进阶插件   : Cinemachine.dll, Unity.TextMeshPro.dll,
             Unity.AI.Navigation.dll, Unity.Timeline.dll 等 10 个
引擎模块   : 67 个
程序集总数 : 99 个
资源文件   : 9 个, 总计 164.0 MB
--------------------------------------------------------
评测结果:
[通过] 必备配置文件完整 — 全部存在
[通过] 包含自定义代码程序集 — Assembly-CSharp.dll
[通过] 使用进阶功能插件 — 命中 10 个
[未通过] 无超大资源文件（>100MB） — 偏大: sharedassets1.assets.resS
综合评分 : 75 / 100
========================================================
```

## 技术栈

Python 3.11 · Docker

## 项目展示


https://github.com/user-attachments/assets/f6c9ff05-be61-4856-b019-abb82f8ec19a




