# Transfer quiz — 10 items  *(status: released, not administered)*

> **Not administered.** This report makes no learning claim. The instrument is shipped so that the
> claim it would support is available to whoever runs it next. Do not fill it in yourself or with a
> model and report the result as learning.

**Administration.** Before playing: 8 minutes, no dictionary, individual. Then play chapters 1–4
(about 12 minutes). Then the same sheet again, 8 minutes. Same order both times.

**Scoring.** 1 point per item, 10 points total. Item 7 counts only if the reasoning is shown.

**Report separately:** how far each participant got (chapter reached), because completion is itself
a result.

> Items are in Chinese because the lesson, the story and the learners are Chinese. English glosses
> are for the appendix.

---

### 直接回忆 / Direct recall (3)

1. 「词」和「字」不是一回事。下面哪一个说法是对的？
   - A 一个字就是一个词
   - B 一个词可以由两个字组成，也可以由三个字组成
   - C 中文没有词
   *(gloss: a word can be one or more characters; this is the tokenisation boundary)*

2. 一个模型「内在评估」分数高，说明什么？
   - A 它在真实任务上一定更好
   - B 它在自己的测试集上表现好，别的不能保证
   - C 它的训练数据更大
   *(gloss: intrinsic score is about the benchmark, not the downstream task)*

3. 「词性」指的是什么？
   - A 这个词有几个字
   - B 这个词在句子里是名词、动词还是别的
   - C 这个词出现的次数
   *(gloss: part of speech)*

### 应用到新句 / Apply to an unseen sentence (5)

4. 「他把门**锁**上了。」和「门上有一把**锁**。」里的「锁」，词性一样吗？
   - A 一样，都是名词
   - B 一样，都是动词
   - C 不一样，前者是动词，后者是名词

5. 系统把「韩敬」存成了「韩静」。这两串字之间的距离是？
   - A 0
   - B 1
   - C 2

6. 「我 昨天 去了 图书馆」在中文里通常被切成几个词？
   - A 3
   - B 4
   - C 5

7. 下面三句话，「苹果」出现得最多的是哪一句？出现得多，是不是就说明它更重要？（要写出理由）
   - A 我吃了一个苹果。
   - B 苹果苹果苹果，摊子上全是苹果。
   - C 他买了一台苹果电脑。
   *(gloss: frequency vs. importance — the Zipf trap)*

8. 「签」「签字」「签下」三个形式，如果要归到一个词，归到哪个？
   - A 签
   - B 签字
   - C 三个是不同的词

### 反查 / Reverse (1)

9. 「搬迁令」这三个字，按构词拆开应该是？
   - A 搬迁 / 令（一个双音节词 + 一个词）
   - B 搬 / 迁 / 令（三个语素）
   - C 三个字就是三个词
   *(gloss: trisyllabic compounds are built from morphemes, not from three words)*

### 迁移 / Transfer (1)

10. 课堂上没有讲过：如果一句话里「的」字丢了，系统还能不能正确切词？说一个你判断的理由。
    *(open answer, 1 point for any coherent reason that references tokenisation or word boundaries)*

---

## Answer key (do not print on the student sheet)

1 B · 2 B · 3 B · 4 C · 5 B · 6 B（我/昨天/去/了/图书馆 → 4 至 5，按所用切分标准；判定时以「不是按字切」为准） ·
7 B；理由须指出「出现次数多 ≠ 更重要」（TF-IDF 的方向）· 8 A · 9 B（搬迁令 = 搬 + 迁 + 令，三个语素）· 10 开放，理由须涉及切词边界或统计模型
