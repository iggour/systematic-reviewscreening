# Search strategies v3 — AI in paediatric developmental neuroimaging evidence map

v3 取代 v2。改动依据：对 v2 PubMed 结果抽样 120 篇后发现的噪音来源，以及与旧版 909 篇纳入文献的召回对照（见第七节）。
检索范围：2015-01-01 至 2025-12-31。

## 一、设计逻辑

**组合：AI AND 影像 AND ( (人群 AND (癫痫/脑瘫 OR 需人群限定的病名)) OR 发育性疾病核心病名 )**，再排除综述等文献类型、纯动物研究、纯 EEG/MEG 研究。

| 块 | v3 相对 v2 的变化 | 原因（抽样中看到的噪音） |
|---|---|---|
| AI | 去掉单独的 "neural network*"，改为 artificial / deep / convolutional / graph / recurrent neural network 等具体短语；**新增** classifier、pattern classification/recognition、MVPA、Gaussian process、hidden Markov、dictionary learning、domain adaptation、contrastive/representation/metric learning、connectome-based predictive modelling、feature selection、LASSO、elastic net、k-means、attention mechanism、perceptron、graph convolutional | "neural network" 在神经科学里常指"脑网络"，带进大量无 AI 的 fMRI 研究；同时，旧版纳入的 80 篇 ASD/ADHD 机器学习研究摘要里只写 "classifier""hidden Markov" 等词，v2 漏掉了 |
| 人群 AND 脑 | **删除**这一路 | 这一路带进了大量范围外研究：儿童脑肿瘤、外伤、卒中、正常发育/脑龄/婴儿脑分割、抑郁/创伤等精神心理研究 |
| 病名 | 拆成两组。核心组（本身就是发育起病：ASD、ADHD、ID、皮质发育畸形、胼胝体发育不全、TSC、神经管缺陷、遗传代谢病等）单独成立；需人群组（脑积水、Chiari、小头畸形、线粒体病、白质脑病、Wilson 病等）必须同时满足人群块 | 脑积水、Chiari 带进了大量成人正常压力脑积水、蛛网膜下腔出血后脑积水 |
| 缩写 | 去掉单独的 ASD、FCD；heterotopi* 改为限定的灰质异位短语 | ASD 匹配到 "atrial septal defect"、"amorphous solid dispersion"；heterotopi* 匹配到"异位胰腺" |
| 排除 | 新增：标题是 EEG/MEG、且摘要里没有任何影像词的研究；Clinical Trial Protocol | 纯 EEG 研究通过 "functional connectivity" 混进来 |

**范围决定（需要写进 Methods 2.2）**：没有目标疾病的研究（正常发育、脑龄预测、正常婴儿/胎儿脑分割、超分辨率等方法学研究）**不纳入**。这同时回答了审稿人 1 的问题："studies without a disorder target were classified how?"

---

## 二、PubMed（MEDLINE）— 已运行，见检索日志

```
#1 AI
"Artificial Intelligence"[Mesh] OR "Neural Networks, Computer"[Mesh] OR "Support Vector Machine"[Mesh]
OR "Pattern Recognition, Automated"[Mesh]
OR "artificial intelligence"[tiab] OR "machine learning"[tiab] OR "deep learning"[tiab]
OR "artificial neural network*"[tiab] OR "deep neural network*"[tiab] OR "convolutional neural network*"[tiab]
OR "graph neural network*"[tiab] OR "recurrent neural network*"[tiab] OR "neural network model*"[tiab]
OR "neural network classifier*"[tiab] OR "neural network-based"[tiab] OR perceptron*[tiab]
OR "graph convolutional"[tiab] OR convolutional[tiab] OR CNN[tiab] OR "support vector"[tiab] OR SVM[tiab]
OR "random forest*"[tiab] OR "decision tree*"[tiab] OR "gradient boosting"[tiab] OR XGBoost[tiab]
OR "naive Bayes"[tiab] OR "nearest neighbor*"[tiab] OR "nearest neighbour*"[tiab] OR transformer*[tiab]
OR autoencoder*[tiab] OR "U-Net"[tiab] OR "generative adversarial"[tiab] OR "supervised learning"[tiab]
OR "unsupervised learning"[tiab] OR "self-supervised"[tiab] OR "semi-supervised"[tiab]
OR "transfer learning"[tiab] OR "ensemble learning"[tiab] OR "federated learning"[tiab] OR radiomic*[tiab]
OR "computer-aided diagnosis"[tiab] OR classifier*[tiab] OR "pattern classification"[tiab]
OR "pattern recognition"[tiab] OR "multivariate pattern"[tiab] OR MVPA[tiab] OR "Gaussian process*"[tiab]
OR "hidden Markov"[tiab] OR "dictionary learning"[tiab] OR "representation learning"[tiab]
OR "contrastive learning"[tiab] OR "domain adaptation"[tiab] OR "metric learning"[tiab]
OR "connectome-based predictive"[tiab] OR "feature selection"[tiab] OR "elastic net"[tiab] OR LASSO[tiab]
OR "k-means"[tiab] OR "attention mechanism*"[tiab] OR "multi-view learning"[tiab]

#2 Imaging
"Neuroimaging"[Mesh] OR "Magnetic Resonance Imaging"[Mesh] OR "Magnetic Resonance Spectroscopy"[Mesh]
OR "Positron-Emission Tomography"[Mesh] OR "Tomography, X-Ray Computed"[Mesh] OR "Echoencephalography"[Mesh]
OR "Ultrasonography, Prenatal"[Mesh] OR "Spectroscopy, Near-Infrared"[Mesh]
OR neuroimag*[tiab] OR MRI[tiab] OR "magnetic resonance"[tiab] OR fMRI[tiab] OR "resting-state"[tiab]
OR "functional connectivity"[tiab] OR "diffusion tensor"[tiab] OR "diffusion-weighted"[tiab]
OR "diffusion MRI"[tiab] OR "diffusion imaging"[tiab] OR DTI[tiab] OR tractograph*[tiab] OR PET[tiab]
OR "positron emission"[tiab] OR "computed tomography"[tiab] OR CT[tiab] OR ultrasound[tiab]
OR ultrasonograph*[tiab] OR neurosonograph*[tiab] OR "cranial ultrasound"[tiab] OR "head ultrasound"[tiab]
OR fNIRS[tiab] OR "near-infrared spectroscopy"[tiab] OR "MR spectroscopy"[tiab]
OR "magnetic resonance spectroscopy"[tiab] OR MRS[tiab]

#3 Population (paediatric incl. fetal)
"Child"[Mesh] OR "Infant"[Mesh] OR "Adolescent"[Mesh] OR "Fetus"[Mesh] OR "Pediatrics"[Mesh]
OR "Prenatal Diagnosis"[Mesh] OR child*[tiab] OR paediatric*[tiab] OR pediatric*[tiab] OR infan*[tiab]
OR neonat*[tiab] OR newborn*[tiab] OR preterm[tiab] OR prematur*[tiab] OR toddler*[tiab]
OR preschool*[tiab] OR "school-age*"[tiab] OR adolescen*[tiab] OR youth*[tiab] OR teen*[tiab]
OR juvenile*[tiab] OR fetal[tiab] OR fetus*[tiab] OR foetal[tiab] OR foetus*[tiab] OR prenatal[tiab]
OR antenatal[tiab] OR "in utero"[tiab] OR perinatal[tiab]

#4 Epilepsy / cerebral palsy (require #3)
"Epilepsy"[Mesh] OR "Seizures"[Mesh] OR "Cerebral Palsy"[Mesh] OR epilep*[tiab] OR seizure*[tiab]
OR "infantile spasms"[tiab] OR "cerebral palsy"[tiab]

#5 Disorders that also occur in adults (require #3)
"Hydrocephalus"[Mesh] OR "Leukoencephalopathies"[Mesh] OR "Mitochondrial Diseases"[Mesh]
OR hydroceph*[tiab] OR Chiari[tiab] OR microcephal*[tiab] OR "megalencephaly"[tiab]
OR leukoencephalopath*[tiab] OR hypomyelinat*[tiab] OR "mitochondrial disease*"[tiab]
OR "mitochondrial disorder*"[tiab] OR "Wilson disease"[tiab] OR peroxisomal[tiab] OR "urea cycle"[tiab]

#6 Core developmental brain disorders (stand alone)
-- NDD
"Neurodevelopmental Disorders"[Mesh] OR autis*[tiab] OR "autism spectrum"[tiab] OR "attention deficit"[tiab]
OR ADHD[tiab] OR "intellectual disabilit*"[tiab] OR "developmental delay"[tiab]
OR "developmental disorder*"[tiab] OR "neurodevelopmental disorder*"[tiab] OR dyslexi*[tiab]
OR "learning disorder*"[tiab] OR "learning disabilit*"[tiab] OR "developmental coordination disorder"[tiab]
OR Tourette*[tiab] OR "tic disorder*"[tiab] OR "language disorder*"[tiab] OR "developmental language"[tiab]
OR "neurodevelopmental impairment*"[tiab] OR "neurodevelopmental outcome*"[tiab]
OR "neurodevelopmental deficit*"[tiab] OR "neurodevelopmental delay*"[tiab]
OR "developmental disabilit*"[tiab] OR "fetal alcohol"[tiab]
-- CBM
OR "Nervous System Malformations"[Mesh] OR "Malformations of Cortical Development"[Mesh]
OR "Tuberous Sclerosis"[Mesh] OR "Neural Tube Defects"[Mesh] OR "cortical malformation*"[tiab]
OR "malformation* of cortical development"[tiab] OR "cortical dysplasia"[tiab] OR polymicrogyri*[tiab]
OR lissenceph*[tiab] OR pachygyri*[tiab] OR schizenceph*[tiab] OR "gray matter heterotopi*"[tiab]
OR "grey matter heterotopi*"[tiab] OR "nodular heterotopi*"[tiab] OR "band heterotopi*"[tiab]
OR "subcortical heterotopi*"[tiab] OR "periventricular heterotopi*"[tiab] OR "neuronal heterotopi*"[tiab]
OR hemimegalenceph*[tiab] OR "corpus callosum agenesis"[tiab] OR "agenesis of the corpus callosum"[tiab]
OR "callosal agenesis"[tiab] OR "callosal dysgenesis"[tiab] OR ventriculomegal*[tiab] OR "Dandy-Walker"[tiab]
OR "cerebellar hypoplasia"[tiab] OR "pontocerebellar hypoplasia"[tiab] OR holoprosenceph*[tiab]
OR "neural tube defect*"[tiab] OR myelomeningocel*[tiab] OR "spina bifida"[tiab] OR encephalocel*[tiab]
OR "tuberous sclerosis"[tiab] OR Joubert[tiab] OR "brain malformation*"[tiab] OR "cerebral malformation*"[tiab]
-- IEM
OR "Metabolism, Inborn Errors"[Mesh] OR "inborn error* of metabolism"[tiab] OR "inherited metabolic"[tiab]
OR neurometabolic[tiab] OR leukodystroph*[tiab] OR "Leigh syndrome"[tiab] OR MELAS[tiab]
OR adrenoleukodystroph*[tiab] OR Krabbe[tiab] OR Canavan[tiab] OR "Alexander disease"[tiab]
OR "Pelizaeus-Merzbacher"[tiab] OR phenylketonuri*[tiab] OR mucopolysaccharidos*[tiab]
OR "lysosomal storage"[tiab] OR gangliosidos*[tiab] OR "neuronal ceroid lipofuscinos*"[tiab]
OR "Niemann-Pick"[tiab] OR "glutaric aciduria"[tiab] OR "organic acidemia*"[tiab]
OR "maple syrup urine"[tiab] OR "creatine deficiency"[tiab] OR "GLUT1 deficiency"[tiab] OR Zellweger[tiab]

#7  #1 AND #2 AND ((#3 AND (#4 OR #5)) OR #6)
#8  #7 AND ("2015/01/01"[dp] : "2025/12/31"[dp])
#9  #8 NOT (Review[pt] OR "Systematic Review"[pt] OR "Meta-Analysis"[pt] OR Editorial[pt] OR Letter[pt]
            OR Comment[pt] OR "Published Erratum"[pt] OR "Retracted Publication"[pt] OR "Clinical Trial Protocol"[pt])
#10 #9 NOT (animals[mh] NOT humans[mh])
#11 #10 NOT ((EEG[ti] OR electroencephalogra*[ti] OR MEG[ti] OR magnetoencephalogra*[ti])
            NOT (MRI[tiab] OR fMRI[tiab] OR "magnetic resonance"[tiab] OR PET[tiab] OR "positron emission"[tiab]
                 OR fNIRS[tiab] OR "near-infrared"[tiab] OR ultrasound[tiab] OR "computed tomography"[tiab]))
```

---

## 三、Embase（Ovid，UBC 订阅）— 已运行，见检索日志

UBC 通过 Ovid 提供 Embase（Embase 1974 to 2026 December 04）。语法为 Ovid：`exp 主题词/` 为扩展的 Emtree 主题词，`.ti,ab,kw.` 为标题/摘要/作者关键词，`*` 为截词。"Map Term to Subject Heading" 关闭。

与 PubMed 的两处对应调整（运行时验证后做出）：
- **不使用 `exp intellectual impairment/`**：这个 Emtree 词扩展后包含痴呆和认知障碍，单它一项就带进 4,409 篇（当时总数 6,613）。智力障碍改由自由词 intellectual disabilit* 覆盖。
- **`exp inborn error of metabolism/` 必须同时出现脑/神经相关词**：这个 Emtree 词范围远大于 MeSH，覆盖大量与脑无关的代谢病。

```
#1  artificial intelligence/ or exp machine learning/ or exp deep learning/ or exp artificial neural network/
    or exp support vector machine/ or exp random forest/ or exp radiomics/ or automated pattern recognition/
#2  (artificial intelligence or machine learning or deep learning or artificial neural network*
    or deep neural network* or convolutional neural network* or graph neural network*
    or recurrent neural network* or neural network model* or neural network classifier*
    or neural network based or perceptron* or graph convolutional or convolutional or cnn
    or support vector or svm or random forest* or decision tree* or gradient boosting or xgboost
    or naive bayes or nearest neighbo* or transformer* or autoencoder* or u net
    or generative adversarial or supervised learning or unsupervised learning or self supervised
    or semi supervised or transfer learning or ensemble learning or federated learning or radiomic*
    or computer aided diagnosis or classifier* or pattern classification or pattern recognition
    or multivariate pattern or mvpa or gaussian process* or hidden markov or dictionary learning
    or representation learning or contrastive learning or domain adaptation or metric learning
    or connectome based predictive or feature selection or elastic net or lasso or k means
    or attention mechanism* or multi view learning).ti,ab,kw.
#3  1 or 2
#4  exp neuroimaging/ or exp nuclear magnetic resonance imaging/ or exp functional magnetic resonance imaging/
    or exp diffusion tensor imaging/ or exp diffusion weighted imaging/ or exp positron emission tomography/
    or exp x-ray computed tomography/ or exp echoencephalography/ or exp fetus echography/
    or exp "near infrared spectroscopy"/ or exp nuclear magnetic resonance spectroscopy/
    or (neuroimag* or mri or magnetic resonance or fmri or resting state or functional connectivity
    or diffusion tensor or diffusion weighted or diffusion mri or diffusion imaging or dti or tractograph*
    or pet or positron emission or computed tomography or ct or ultrasound or ultrasonograph*
    or neurosonograph* or cranial ultrasound or head ultrasound or fnirs or "near infrared spectroscopy"
    or mr spectroscopy or magnetic resonance spectroscopy or mrs).ti,ab,kw.
#5  exp child/ or exp adolescent/ or exp infant/ or exp newborn/ or exp fetus/ or exp pediatrics/
    or exp prenatal diagnosis/ or (child* or paediatric* or pediatric* or infan* or neonat* or newborn*
    or preterm or prematur* or toddler* or preschool* or school age* or adolescen* or youth* or teen*
    or juvenile* or fetal or fetus* or foetal or foetus* or prenatal or antenatal or in utero
    or perinatal).ti,ab,kw.
#6  exp epilepsy/ or exp seizure/ or exp cerebral palsy/
    or (epilep* or seizure* or infantile spasms or cerebral palsy).ti,ab,kw.
#7  exp hydrocephalus/ or exp leukoencephalopathy/ or exp mitochondrial disease/ or exp microcephaly/
    or (hydroceph* or chiari or microcephal* or megalencephaly or leukoencephalopath* or hypomyelinat*
    or mitochondrial disease* or mitochondrial disorder* or wilson disease or peroxisomal
    or urea cycle).ti,ab,kw.
#8  exp developmental disorder/ or exp autism/ or exp attention deficit hyperactivity disorder/
    or exp developmental delay/ or exp dyslexia/ or exp Gilles de la Tourette syndrome/
    or exp fetal alcohol syndrome/ or exp brain malformation/ or exp neural tube defect/
    or exp tuberous sclerosis/ or exp leukodystrophy/
    or (exp inborn error of metabolism/ and (brain* or cerebr* or neur* or white matter or leuko*
        or encephal* or myelin*).ti,ab,kw.)
    or (autis* or autism spectrum or attention deficit or adhd or intellectual disabilit*
    or developmental delay or developmental disorder* or neurodevelopmental disorder* or dyslexi*
    or learning disorder* or learning disabilit* or developmental coordination disorder or tourette*
    or tic disorder* or language disorder* or developmental language or neurodevelopmental impairment*
    or neurodevelopmental outcome* or neurodevelopmental deficit* or neurodevelopmental delay*
    or developmental disabilit* or fetal alcohol or cortical malformation*
    or malformation* of cortical development or cortical dysplasia or polymicrogyri* or lissenceph*
    or pachygyri* or schizenceph* or gray matter heterotopi* or grey matter heterotopi*
    or nodular heterotopi* or band heterotopi* or subcortical heterotopi* or periventricular heterotopi*
    or neuronal heterotopi* or hemimegalenceph* or corpus callosum agenesis
    or agenesis of the corpus callosum or callosal agenesis or callosal dysgenesis or ventriculomegal*
    or dandy walker or cerebellar hypoplasia or pontocerebellar hypoplasia or holoprosenceph*
    or neural tube defect* or myelomeningocel* or spina bifida or encephalocel* or tuberous sclerosis
    or joubert or brain malformation* or cerebral malformation* or inborn error* of metabolism
    or inherited metabolic or neurometabolic or leukodystroph* or leigh syndrome or melas
    or adrenoleukodystroph* or krabbe or canavan or alexander disease or pelizaeus merzbacher
    or phenylketonuri* or mucopolysaccharidos* or lysosomal storage or gangliosidos*
    or neuronal ceroid lipofuscinos* or niemann pick or glutaric aciduria or organic acidemia*
    or maple syrup urine or creatine deficiency or glut1 deficiency or zellweger).ti,ab,kw.
#9  3 and 4 and ((5 and (6 or 7)) or 8)
#10 limit 9 to yr="2015 - 2025"
#11 limit 10 to (article or article in press or conference paper)
#12 11 not (exp animal/ not exp human/)
#13 (eeg or electroencephalogra* or meg or magnetoencephalogra*).ti. not (mri or fmri or magnetic resonance
    or pet or positron emission or fnirs or "near infrared" or ultrasound or computed tomography).ti,ab.
#14 12 not 13
```

#11 是文献类型限定：保留期刊原创文章、在线优先文章、会议全文，排除 conference abstract、review、letter、editorial、note。
注意：Ovid 检索历史里的实际行号和上面不同（中间穿插了几行诊断性检索），上面是整理后的等价版本，命中数见检索日志。

---

## 四、IEEE Xplore（Command Search）— 已运行（2026-12-08），见检索日志

IEEE 对单条检索式的长度有限制，因此拆成 4 条子检索，分别导出后合并去重。过滤条件：年份 2015–2025；内容类型 Journals + Conferences + Early Access。

```
[AI] ("All Metadata":"machine learning" OR "All Metadata":"deep learning"
 OR "All Metadata":"artificial intelligence" OR "All Metadata":"convolutional"
 OR "All Metadata":"neural network model" OR "All Metadata":"graph neural network"
 OR "All Metadata":"support vector" OR "All Metadata":"random forest" OR "All Metadata":classifier
 OR "All Metadata":transformer OR "All Metadata":autoencoder OR "All Metadata":radiomics
 OR "All Metadata":"pattern recognition")

[IMG] ("All Metadata":MRI OR "All Metadata":"magnetic resonance" OR "All Metadata":fMRI
 OR "All Metadata":diffusion OR "All Metadata":PET OR "All Metadata":"computed tomography"
 OR "All Metadata":ultrasound OR "All Metadata":fNIRS OR "All Metadata":"near-infrared"
 OR "All Metadata":spectroscopy OR "All Metadata":neuroimaging)
```

IEEE-1（人群 × 癫痫/脑瘫/需人群限定的病名）：
```
[AI] AND [IMG] AND
("All Metadata":child* OR "All Metadata":pediatric OR "All Metadata":paediatric
 OR "All Metadata":infant* OR "All Metadata":neonat* OR "All Metadata":newborn
 OR "All Metadata":preterm OR "All Metadata":adolescen* OR "All Metadata":fetal OR "All Metadata":fetus)
AND ("All Metadata":epilepsy OR "All Metadata":seizure OR "All Metadata":"cerebral palsy"
 OR "All Metadata":hydrocephalus OR "All Metadata":Chiari OR "All Metadata":microcephaly
 OR "All Metadata":mitochondrial OR "All Metadata":leukoencephalopathy)
```

IEEE-2（NDD）：
```
[AI] AND [IMG] AND
("All Metadata":autism OR "All Metadata":ADHD OR "All Metadata":"attention deficit"
 OR "All Metadata":"intellectual disability" OR "All Metadata":"developmental delay"
 OR "All Metadata":neurodevelopmental OR "All Metadata":dyslexia OR "All Metadata":Tourette
 OR "All Metadata":"fetal alcohol")
```

IEEE-3（CBM）：
```
[AI] AND [IMG] AND
("All Metadata":"cortical dysplasia" OR "All Metadata":"cortical development"
 OR "All Metadata":polymicrogyria OR "All Metadata":lissencephaly OR "All Metadata":heterotopia
 OR "All Metadata":"corpus callosum agenesis" OR "All Metadata":ventriculomegaly
 OR "All Metadata":"tuberous sclerosis" OR "All Metadata":"brain malformation"
 OR "All Metadata":"spina bifida" OR "All Metadata":"neural tube")
```

IEEE-4（IEM）：
```
[AI] AND [IMG] AND
("All Metadata":"inborn error" OR "All Metadata":"inherited metabolic"
 OR "All Metadata":leukodystrophy OR "All Metadata":neurometabolic
 OR "All Metadata":"Leigh syndrome" OR "All Metadata":phenylketonuria
 OR "All Metadata":mucopolysaccharidosis OR "All Metadata":"lysosomal storage")
```

---

## 五、配套的纳入/排除标准（第 6 条）

- **年龄**：影像采集时 (a) 全部受试者 < 18 岁（含胎儿），或 (b) 混合年龄队列中儿童/青少年亚组单独建模或单独报告，或 (c) 报告的平均/中位年龄 < 18 岁（**已确认保留**）。
- **胎儿**：胎儿 MRI / 产前超声明确纳入。
- **模态**：structural MRI / fMRI / diffusion / MRS / PET / CT / cranial & fetal ultrasound / fNIRS / multimodal。EEG/MEG 单独使用时不属于影像，排除。
- **Quantitative neuroimaging 的操作定义**：AI 模型的输入或输出是从影像数据中计算出的定量信息（体素/像素强度、形态测量、连接性、弥散参数、代谢物浓度、学习到的表征）。
- **无疾病目标的研究**：排除（正常发育、脑龄、正常脑分割、图像重建等方法学研究）。
- **疾病分类**：NDD / CBM / IEM / 其他儿童起病神经系统疾病（癫痫、脑瘫），细则在第 2 步确定。

## 六、运行时需要记录

每个平台记录：平台和接口、运行日期、每一行的命中数、导出格式（勾选作者单位字段）。三库合并后报告去重数。
最后整理成 Supplementary Table S1；PRISMA-ScR checklist 作为 Supplementary S2。

## 七、PubMed 检索式的验证记录（可写进 Methods 或补充材料）

| 版本 | PubMed 命中 | 召回旧版纳入文献（旧版 909 篇中 700 篇可在 PubMed 检到） |
|---|---|---|
| v1（原稿） | 165 | — |
| v2 | 4,058 | 573 |
| v3（最终） | 1,783 | 514 |

v3 比 v2 少召回的旧版文献，逐条看过标题：绝大多数是按新标准本来就应排除的研究（正常发育/脑龄、婴儿脑分割、抑郁/创伤/精神病性症状、成人研究）。v2 的 4,058 篇里随机抽 120 篇，按标题判断相关的约三分之一；v3 随机抽 80 篇，相关的约一半，另有约 10 篇需要看摘要才能判断。
