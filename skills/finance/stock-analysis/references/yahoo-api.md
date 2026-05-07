# Yahoo Finance API

## 实时行情

```bash
# 美股
curl -s 'https://query1.finance.yahoo.com/v8/finance/chart/AAPL?range=1d&interval=1d'

# 港股
curl -s 'https://query1.finance.yahoo.com/v8/finance/chart/0700.HK?range=1d&interval=1d'
```

## 热门美股代码

| 公司 | 代码 | 公司 | 代码 |
|-----|:----:|:----:|:----:|
| 英伟达 | NVDA | 苹果 | AAPL |
| 特斯拉 | TSLA | 微软 | MSFT |
| 台积电 | TSM | Meta | META |

## 指数（注意 ^ 符号需要 URL 编码）

```bash
# 标普500
curl -s 'https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?range=1d&interval=1d'
# 纳斯达克
curl -s 'https://query1.finance.yahoo.com/v8/finance/chart/%5EIXIC?range=1d&interval=1d'
# 恒生指数
curl -s 'https://query1.finance.yahoo.com/v8/finance/chart/%5EHSI?range=1d&interval=1d'
```

## 注意事项

免费版数据约 15 分钟延时。Yahoo 可能被限流，加 User-Agent 头。
