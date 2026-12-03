# 彩票相关高被引论文综述（100 篇）

本文档是这个仓库的文献背景：报告里每一条"按论文结论"的判断，都能在这里找到出处。

## 检索方法

- **数据源**：[OpenAlex](https://openalex.org)，按被引次数排序，检索时间为 2026 年 12 月。
- **关键词**：约 40 组英文标题关键词，包括 lotto、lottery winners、jackpot、Powerball、lottery numbers、gambler's fallacy、lottery China 等。
- **人工筛选**：剔除只是标题里带 "lottery" 的无关论文，包括机器学习里的"彩票假设"（Lottery Ticket Hypothesis）、签证或学校摇号、"彩票型股票"、实验经济学里作为抽象概念的 lottery、视频彩票机（VLT）成瘾研究等。

**注意事项**

- OpenAlex 的被引次数通常比 Google Scholar 低 30–60%。
- 中文知网（CNKI）论文不在检索范围内。
- 要点栏是对论文结论的概括，带"约"的数字请按原文核对。
- ★ 表示使用了开奖期次、销售或行政记录等大样本真实数据，数据支撑最强。

## 对大乐透最重要的结论

| # | 结论 | 主要出处 | 本仓库验证 |
|---|---|---|---|
| 1 | 开奖号码相互独立，往期数据不能预测下一期；"追冷"（赌徒谬误）、"追热"（热手谬误）都是认知偏差 | Clotfelter & Cook 1993；Suetens 等 2015；Management Science 2019 | ✓ 2013 年后的卡方检验、游程检验、回测都符合随机 |
| 2 | 彩民选号高度不均匀，偏爱生日数字、幸运数字和整齐图案 | Simon 1998；Farrell 等 2000 | ✓ 用二等奖注数反推，月份数字、连号、吉利数被更多人选 |
| 3 | 浮动奖金按人平分，所以选冷门组合**不提高中奖概率，但提高中奖后的期望奖金** | Cook & Clotfelter 1993；Farrell 等 2000 | ✓ 报告第 4、5 节 |
| 4 | 彩民主要看头奖有多大，而不是概率多高；奖池滚存期销量暴涨，摊薄每注的头奖份额 | Cook & Clotfelter 1993；Forrest 等 2002；Gulley & Scott 1993 | — |
| 5 | 返奖率约 45–60%，期望回报为负；彩票在经济效果上近似一种累退税 | Clotfelter & Cook 1990；Oster 2004 | — |
| 6 | 中大奖不会带来长期幸福感，会降低劳动供给，中等奖金也不能避免破产 | Brickman 等 1978；Imbens 等 2001；Hankins 等 2011 | — |

## A. 号码选择、往期开奖数据与彩民理性（与本项目最直接相关）

| # | 被引 | 年 | 论文（期刊） | 要点 |
|---|---|---|---|---|
| 1★ | 376 | 1993 | The "Gambler's Fallacy" in Lottery Play（Management Science） | 马里兰州 Pick-3 逐期数据：号码开出后投注量骤降，约 3 个月恢复 |
| 2★ | 91 | 2015 | Predicting Lotto Numbers: Gambler's Fallacy and Hot-Hand Fallacy（JEEA） | 丹麦乐透个人选号数据：上周开出的号少选，反复开出的号多选 |
| 3★ | 64 | 2019 | Judgment Error in Lottery Play: When the Hot Hand Meets the Gambler's Fallacy（Management Science） | 用真实投注数据检验两种谬误同时存在 |
| 4★ | 157 | 2008 | Gambling at Lucky Stores（AER） | 德州：卖出头奖的店之后数周销量升约 12–38% |
| 5★ | 108 | 2011 | Testing Game Theory in the Field: Swedish LUPI Lottery Games（AEJ Micro） | 每日数万注的真实数据，选号整体接近均衡预测 |
| 6★ | 83 | 2000 | The Demand for Lotto: The Role of Conscious Selection（JBES） | 有意识选号导致热门组合期望回报更低 |
| 7★ | 51 | 1998 | Distribution of Combinations Chosen by UK National Lottery Players（JRU） | 英国 6/49 选号高度不均匀，部分组合每期数千人同选 |
| 8★ | 68 | 1995 | Testing for Efficiency in Lotto Markets（Economic Inquiry） | 滚存期期望值变化与销量的关系 |
| 9★ | 45 | 2004 | Lotto Fever: Do Lottery Players Act Rationally Around Large Jackpots?（Econ Letters） | 大奖池时期的购买行为 |
| 10★ | 42 | 2000 | Testing for Rational Expectations in the UK National Lottery（Applied Econ） | 用逐期销售数据检验理性预期 |
| 11★ | 32 | 2007 | Efficiency of Betting Markets: Evidence from the French 6/49 Lotto（J. Applied Statistics） | 法国开奖与分奖数据，冷门组合分奖更多 |
| 12 | 55 | 1992 | Cognitive Biases in Playing the Lottery: Estimating the Odds and Choosing the Numbers（JASP） | 普遍低估中奖难度，回避连号 |
| 13 | 58 | 2001 | Underlying Cognitions in the Selection of Lottery Tickets | 选号背后的认知过程 |
| 14 | 49 | 2001 | Promoting and Countering Consumer Misconceptions of Random Events（JPP&M） | 控制错觉与彩票营销 |
| 15 | 39 | 1991 | Desire for Control: Gambling Behavior in Lotto and Bingo Players | 控制欲与自选号 |
| 16 | 30 | 1981 | Some Lotto Numbers from an Extension of Turán's Theorem | 组合数学：保证中 k 个号所需的最少注数 |
| 17★ | 87 | 2003 | Assessing Individual Risk Attitudes Using Field Data from Lottery Games（REStat） | 用真实博彩数据估计风险偏好 |

## B. 需求、头奖规模、奖池滚存与价格弹性

| # | 被引 | 年 | 论文 | 要点 |
|---|---|---|---|---|
| 18 | 245 | 1990 | On the Economics of State Lotteries（JEP） | 综述：返奖约 50%、隐性税、乐透设计 |
| 19★ | 116 | 1991 | The Peculiar Scale Economies of Lotto（NBER / AER） | 人口多 → 奖池大 → 人均销量高；彩民看奖池而非概率 |
| 20★ | 226 | 1999 | Gamblers Favor Skewness, Not Risk（Econ Letters） | 美国上百种彩票游戏：奖金分布的偏度显著提升销量 |
| 21★ | 171 | 2002 | Buying a Dream: Alternative Models of Demand for Lotto（Economic Inquiry） | 头奖规模模型优于期望值模型 |
| 22★ | 144 | 1993 | The Demand for Wagering on State-Operated Lotto Games（NTJ） | 以滚存为自然实验估计弹性，需求富有弹性 |
| 23★ | 142 | 1999 | The Welfare Effects of Lotto: Evidence from the UK（JPubE） | 利用滚存估计福利效应 |
| 24★ | 134 | 1999 | Time Series Analysis of UK Lottery Sales: Price Elasticities（OBES） | 长短期弹性，有"上瘾"迹象 |
| 25★ | 106 | 2000 | Elasticity of Demand for UK National Lottery Tickets（NTJ） | 弹性约 −1 |
| 26 | 58 | 1995 | The Lotto and Expected Net Revenue（NTJ） | 奖池设计与收入 |
| 27 | 60 | 1992 | Size and Frequency of Prizes as Determinants of Demand（OBHDP） | 奖金大小与中奖频率之间的权衡 |
| 28★ | 54 | 2004 | State Lottery Revenue: The Importance of Game Characteristics（PFR） | 游戏设计决定收入 |
| 29 | 49 | 1990 | Lotto Sales Stagnation: Product Maturity or Small Jackpots? | 销量停滞源于奖池太小 |
| 30★ | 42 | 2004 | Substitution between Games in the UK National Lottery | 不同游戏之间的替代 |
| 31★ | 41 | 1999 | Gambling on Lotto Numbers: Semi-weekly Turnover Data（OBES） | 周三与周六开奖之间的替代/互补 |
| 32 | 37 | 2006 | Dueling Jackpots: Competing Lotto Games | 竞争乐透之间的关系 |
| 33 | 35 | 1997 | Elasticity of Demand for Lotto Tickets and Welfare Effects | 弹性与福利 |
| 34 | 57 | 1994 | Demand for Lottery Products in Massachusetts | 州级需求 |
| 35 | 36 | 1989 | The Demand for Lottery Products（NBER） | 早期需求研究 |
| 36★ | 209 | 2005 | State Lotteries and Consumer Behavior（JPubE） | 买彩票的钱挤占了家庭其他消费 |
| 37★ | 46 | 2010 | Is Lottery Gambling Addictive?（AEJ Policy） | 购买行为的持续性 |
| 38 | 154 | 2007 | Hitting the Jackpot or Hitting the Skids | 娱乐动机与贫困动机 |
| 39 | 218 | 2008 | Subjective Relative Income and Lottery Ticket Purchases（JBDM） | 自觉"穷"会多买 |
| 40 | 158 | 1965 | Why Do People Buy Lottery Tickets?（JPE） | 支出不可分性理论 |
| 41 | 118 | 1996 | Evolution of Attitudes to Risk: Lottery Tickets and Relative Wealth（GEB） | 相对财富理论 |
| 42 | 46 | 2004 | The Stochastic Nature of Purchasing Lottery Products | 购买频率模型 |
| 43 | 45 | 2010 | Double Hurdle Approach and Zeros in Gambling Survey Data | 是否参与与花多少分开建模 |
| 44 | 34 | 2009 | Inter-temporal Differences in Income Elasticity（NTJ） | 收入弹性随时间的变化 |
| 45 | 111 | 1994 | State Lottery Sales and Economic Activity（NTJ） | 销量与经济周期 |
| 46 | 46 | 1987 | State Lottery Sales: Markets and Game Structure | 市场与游戏结构 |
| 47 | 44 | 1987 | Effect of Maturity and Competition on State Lottery Markets | 市场成熟效应 |
| 48 | 41 | 1995 | Efficiency of Sports and Lottery Betting Markets（Handbook） | 市场效率综述 |
| 49 | 36 | 2008 | Handbook of Sports and Lottery Markets | 手册 |
| 50 | 50 | 2015 | Sports Gambling as Consumption: Demand for Sports Lottery | 体彩需求 |

## C. 区域竞争与跨境购买

| # | 被引 | 年 | 论文 | 要点 |
|---|---|---|---|---|
| 51★ | 130 | 2002 | Cross-Border Lottery Shopping with Spatial Autocorrelation（RSUE） | 跨境购买带走的收入 |
| 52★ | 35 | 2012 | Spatial Competition and Cross-Border Shopping（AEJ Policy） | 邮编级数据，奖池越大跨境越多 |
| 53 | 76 | 2004 | Interstate Competition and State Lottery Revenues（NTJ） | 州际竞争 |
| 54 | 43 | 1990 | Contiguous State Lotteries: Substitutes or Complements? | 相邻州之间 |
| 55 | 55 | 2002 | Has Riverboat Gambling Reduced State Lottery Revenue? | 赌场替代 |
| 56 | 50 | 2001 | Indian Casinos and State Lotteries: Arizona | 赌场替代 |
| 57 | 58 | 1989 | Lottery Effects on Pari-mutuel Tax Revenues（NTJ） | 对赛马税收的影响 |

## D. 财政、累退性与政策

| # | 被引 | 年 | 论文 | 要点 |
|---|---|---|---|---|
| 58★ | 1987 | 1990 | State Lottery Adoptions as Policy Innovations（APSR） | 事件史分析：财政压力推动各州开办彩票 |
| 59 | 117 | 1975 | An Economic Appraisal of State Lotteries（NTJ） | 早期评估 |
| 60 | 124 | 1993 | Fiscal Pressure, Tax Competition, and Introduction of State Lotteries（NTJ） | 开办动因 |
| 61★ | 102 | 2004 | Are All Lotteries Regressive? Evidence from the Powerball（NTJ） | 奖池越大，累退性越弱 |
| 62★ | 89 | 1999 | Tax Incidence of Three Texas Lottery Games（NTJ） | 按收入、种族、教育分析 |
| 63 | 80 | 1995 | Tax Incidence of the Colorado Lottery Instant Game | 即开票累退性 |
| 64 | 50 | 2000 | Income Redistribution Effects of Texas Lottery Games | 再分配效应 |
| 65 | 50 | 1998 | Longitudinal Analysis of Income-Based Regressivity | 纵向分析 |
| 66 | 49 | 1978 | The Incidence of State Lottery Taxes | 税负归宿 |
| 67 | 44 | 2007 | Relative Regressivity of Seven Lottery Games（Applied Econ） | 乐透比即开票的累退性弱 |
| 68★ | 125 | 2008 | Inequality of Fair Play: Lottery Gambling and Social Stratification in Germany（ESR） | 德国阶层差异 |
| 69 | 83 | 1986 | State Lotteries as Fiscal Savior or Fiscal Fraud | 财政效果 |
| 70 | 77 | 1999 | State Lotteries at the Turn of the Century（NGISC 报告） | 美国国会委托报告 |
| 71 | 153 | 1991 | Selling Hope: State Lotteries in America | 经典专著 |
| 72 | 36 | 2004 | Lotto Nothing? Budgetary Impact of State Lotteries | 专款专用被替代 |
| 73 | 36 | 2001 | The Leviathan Lottery? | 收入最大化假说 |
| 74 | 37 | 2006 | State Lotteries: Using State Power to Fleece the Poor | 批判 |
| 75 | 43 | 1976 | An Economic Analysis of the New York State Lottery | 个案 |

## E. 中奖者研究（巨额奖金的因果效应）

| # | 被引 | 年 | 论文 | 要点 |
|---|---|---|---|---|
| 76 | 2877 | 1978 | Lottery Winners and Accident Victims: Is Happiness Relative?（JPSP） | 中奖者并不比对照组更幸福 |
| 77★ | 644 | 2001 | Effect of Unearned Income on Earnings, Savings, Consumption（AER） | 麻省中奖者：每 1 美元奖金约减少 0.11 美元劳动收入 |
| 78★ | 465 | 2005 | Income on Health and Mortality Using Lottery Prizes（JHR） | 瑞典：收入提高降低死亡率 |
| 79★ | 460 | 2011 | Dutch Postcode Lottery: Winners and Their Neighbors（AER） | 中奖户和邻居都多买车，幸福感无变化 |
| 80★ | 382 | 2016 | Wealth, Health, and Child Development: Swedish Lottery Players（QJE） | 财富对成人健康和死亡率基本无影响 |
| 81★ | 308 | 2014 | Winning Big but Feeling No Better?（Health Econ） | 心理健康改善，身体健康不变 |
| 82★ | 158 | 2016 | Politicians' Luck of the Draw: Spanish Christmas Lottery（JPE） | 中奖省份执政党得票上升 |
| 83 | 154 | 2006 | Attitudes toward Redistribution: Lottery Winners | 中奖后更反对遗产税 |
| 84 | 146 | 2004 | Work Centrality and Post-Award Work Behavior | 中奖后是否继续工作 |
| 85★ | 106 | 2019 | Peers' Income and Financial Distress（RFS） | 加拿大：中奖者邻居破产率上升 |
| 86★ | 98 | 2010 | The Ticket to Easy Street?（REStat） | 佛州：中等奖金只推迟、不避免破产 |
| 87★ | 95 | 2017 | Labour Supply Effects of Winning a Lottery（EJ） | 荷兰：劳动供给下降 |
| 88 | 86 | 1987 | Lottery Winners: The Myth and Reality | 访谈 |
| 89 | 62 | 2007 | Unconditional Basic Income: Lottery Winners | 当作基本收入的试点来看 |
| 90 | 60 | 2014 | Does Money Make People Right-Wing? | 中奖后政治立场右移 |

## F. 中国相关（英文文献很少）

| # | 被引 | 年 | 论文 | 要点 |
|---|---|---|---|---|
| 91★ | 46 | 2023 | Gambling Culture and Corporate Financialization: China's Welfare Lottery Sales（PBFJ） | 用各地福彩销量衡量地区博彩文化 |
| 92 | 38 | 2009 | Underground Lotteries in China | 地下六合彩 |
| 93 | 38 | 2014 | Sports Lottery Bettors' Socio-demographics, Personality, Risk Tolerance | 体彩彩民画像 |
| 94 | 37 | 2011 | Problem Gambling Associated with Purchasing Sports Lottery（JGS） | 体彩问题博彩 |

## G. 彩民心理与参与人群

| # | 被引 | 年 | 论文 | 要点 |
|---|---|---|---|---|
| 95 | 270 | 1998 | The Cognitive Psychology of Lottery Gambling: A Theoretical Review | 认知偏差综述 |
| 96 | 190 | 2010 | Lottery Gambling: A Review（JGS） | 综述 |
| 97 | 114 | 2001 | The Psychology of Lottery Gambling | 综述 |
| 98★ | 133 | 2000 | Excessive Gambling Before and After UK National Lottery（Addiction） | 引入国家彩票前后对比 |
| 99 | 132 | 1994 | Predictors of Lottery Gambling Among College Students | 预测因素 |
| 100 | 94 | 2001 | "It Could Be Us!": Factors in UK National Lottery Play | 社会心理因素 |
