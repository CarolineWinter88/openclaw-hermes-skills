# 09. 不同输入类型的处理

本技能支持三种输入类型。每种处理方式不同。

---

## 一、文字描述输入

### 例子

> "上证今天 3200，缩量阴跌，板块基本都没怎么动。"
> "我手里这只 XX 股票，10 块买的，现在 9.5，要不要卖？"

### 处理

直接进入五步流程。**关键是把用户的描述转化为流程图能用的输入**：

| 用户原话 | 提取信息 |
|---------|---------|
| "缩量阴跌" | 量价关系=空（量平/缩价跌） |
| "板块基本都没怎么动" | 板块强弱=中性 |
| "10 块买的现在 9.5" | 浮亏 5%，未触发止损（如果按 5/8 日死叉算） |

如果信息不完整，按 `00-information-gating.md` 的 A 档/B 档规则处理。

---

## 二、K 线截图输入

### 处理流程

#### Step 1：仔细观察截图

逐项检查并明确写出**从图中读到的信息**：

- 当前价格（如图中标注或可从坐标轴读出）
- 近期高低点
- 均线（如图中显示且可识别颜色）
- 量能柱形态
- 是否处于明显箱体或通道
- K 线形态（红绿、影线、实体大小）
- 时间跨度（图中显示几个月/几年的数据）

#### Step 2：明确说出"图中看不清的信息"

例：
> "从图中可识别的信息：
> - 当前价格约 12.30
> - 近 2 个月主要在 11.20~12.80 之间震荡
> - 均线缠绕，颜色无标注，无法分辨具体均线
> - 量能柱显示昨日有明显放大
>
> **图中看不清/没有的信息**：
> - 具体均线数值
> - 板块归属
> - 大盘当时位置
> - 业绩/政策面"

#### Step 3：进入五步流程

对图中无法判断的项，**按 00 文件的 B 档规则降级处理**或**追问用户**。

### 截图输入的常见误区

- ❌ 凭训练数据猜股票代码 → 不要这么做。即使你认得 K 线特征像某只股票，也不要假设。
- ❌ 给具体的均线值（图中没标注的话） → 只能说"约在 X 元附近"
- ❌ 假设当前是哪一天 → 除非图中有时间戳，否则按"截图反映的时点"分析

---

## 三、Excel / CSV 输入

### 处理流程

#### Step 1：读取数据

```python
import pandas as pd
df = pd.read_excel('/mnt/user-data/uploads/xxx.xlsx')
# 或
df = pd.read_csv('/mnt/user-data/uploads/xxx.csv')
print(df.head())
print(df.columns.tolist())
print(df.dtypes)
```

#### Step 2：识别字段

常见字段：
- 日期 / Date / time
- 开盘 / Open
- 最高 / High
- 最低 / Low
- 收盘 / Close
- 成交量 / Volume

如果字段名是中文且明确，直接用。如果不确定字段含义，**先问用户**。

#### Step 3：计算关键指标

```python
# 关键均线
df['MA5']  = df['Close'].rolling(5).mean()
df['MA8']  = df['Close'].rolling(8).mean()
df['MA13'] = df['Close'].rolling(13).mean()
df['MA21'] = df['Close'].rolling(21).mean()
df['MA34'] = df['Close'].rolling(34).mean()
df['MA55'] = df['Close'].rolling(55).mean()
df['MA89'] = df['Close'].rolling(89).mean()

# 量能均值
df['VolMA5'] = df['Volume'].rolling(5).mean()

# 当前数据
latest = df.iloc[-1]
print(f"当前价: {latest['Close']}")
print(f"5/8/13/21/55日均线: {latest['MA5']}, {latest['MA8']}, {latest['MA13']}, {latest['MA21']}, {latest['MA55']}")
print(f"5日均量: {latest['VolMA5']}, 当日量: {latest['Volume']}, 比值: {latest['Volume']/latest['VolMA5']:.2f}")

# 近期波段高低点（找近 60 日的 max/min）
recent = df.tail(60)
print(f"近 60 日高: {recent['High'].max()}, 低: {recent['Low'].min()}")

# 5日和8日均线是否死叉
print(f"5日均线 - 8日均线 = {latest['MA5'] - latest['MA8']:.3f}")
```

#### Step 4：检查 5T/8T 死叉点（核心止损依据）

```python
# 找最近一次 5/8 死叉的时间和价格
df['MA5_above_MA8'] = df['MA5'] > df['MA8']
df['cross'] = df['MA5_above_MA8'].diff()

# 死叉点：MA5 从上方穿到下方
death_cross = df[df['cross'] == -1].tail(1)
golden_cross = df[df['cross'] == 1].tail(1)

if not death_cross.empty:
    print(f"最近一次死叉: {death_cross.index[0]}, 价格: {death_cross['Close'].values[0]}")
if not golden_cross.empty:
    print(f"最近一次金叉: {golden_cross.index[0]}, 价格: {golden_cross['Close'].values[0]}")
```

#### Step 5：把计算结果作为五步流程的客观输入

例如：
- 第三步（趋势均线）：直接给出 5/8/13/21/55 日均线的具体值和当前价格相对位置
- 第五步（个股形态）：基于实际数据判断是否构成立桩量、五线开花等形态
- 共振评分：以数据驱动每个体系的判断，而非主观估计

### Excel 输入的优势

数据齐全的 Excel 是**最可靠的输入**。基于 Excel 的报告应该是最详细、最具体的，所有数字都可以精确到小数点后两位。

### 常见数据问题

- 缺失值（NaN）：在波段开头几行的均线必然为 NaN，这是正常的，过滤即可
- 复权问题：如果数据未复权，可能造成均线扭曲。复盘前最好确认数据是否前复权
- 日期格式：确保 date 列是日期类型，必要时 `pd.to_datetime(df['date'])`

---

## 四、混合输入

用户可能同时给：截图 + 文字 + Excel。**优先级**：

1. **Excel 数据** > 截图 > 文字描述（数据准确度递减）
2. 截图和 Excel 冲突时，以 Excel 为准
3. 文字描述与图片/数据冲突时，以图片/数据为准（用户口述容易主观化）

但**用户的主观信息**（持仓成本、心态、约束条件）只能从文字中获取，这部分任何时候都重要。
