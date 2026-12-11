# Repo Task Bench

用于比较代码改动前后行为的仓库级任务台。样例使用原创库存 CLI，提供任务说明、人工参考补丁及可重复验收。

## 本地 Demo

使用一个为项目新建的 Python 库存 CLI 作为开发样例。任务要求跨业务函数与命令行入口增加库存阈值筛选，保留默认行为、行格式和顺序。

在本目录执行 `python3 demo.py`。脚本将样例复制到临时 Git 仓库，对原始版本运行验收，应用人工参考补丁，再运行同一组验收。验收覆盖默认清单、严格小于阈值、顺序、零阈值、非法参数及业务函数复用。需要 Python 3.11 或以上和 Git。

`propose.py` 将样例源码和任务描述发送给 InfiniLM Chat Completions 接口，并把一次有效工具调用转换为候选补丁。配置端点和模型名后运行：

```sh
python3 propose.py --endpoint "$INFINILM_ENDPOINT" --model "$INFINILM_MODEL" > candidate.patch
```

如网关要求令牌，从环境变量 `INFINILM_API_KEY` 读取。脚本将候选补丁写入标准输出。候选补丁需复核后在独立工作区运行验收。已使用本地模拟 HTTP 响应确认请求格式及补丁可应用，指定模型联调待办。[InfiniLM 工具调用说明](https://github.com/InfiniTensor/InfiniLM/blob/main/docs/tool-calling.md)
