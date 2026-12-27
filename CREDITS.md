# 创作说明与参考资料

## 向目录图的创作者致谢

我们最初在微信转发中看到这张《大眠理论》目录图。图里的学生想等模型进步再开工，睡前安排好任务，八小时后醒来却发现 AI 还在等授权。感谢原图创作者。这个玩笑让我们想认真讨论一个问题，假如明年的 AI 能做得更好，今天还值得花时间学什么？

转发的图片没有署名，也没有附上原帖链接。我们尚未确认作者和首发地址。**课程的 CC BY 4.0 和代码的 MIT 许可均不包含这张目录图。**

[![《大眠理论》第七版上册目录图，列出大眠的基本概念、入睡时机、人机协作、唤醒机制和成果答辩五章](docs/big-sleep-contents.jpg)](docs/big-sleep-contents.jpg)

[查看原尺寸图片，1024 × 1536 像素](docs/big-sleep-contents.jpg)

如果你见过原帖，欢迎[提供公开链接](https://github.com/JyiDeng/Big-Sleep-Course-101/issues)。请尽量注明发布日期、页面上能看到的作者署名，以及判断创作者身份的依据。请勿提交私人聊天截图、联系方式和未获许可的图片。核实后会在首页和本页补充作者希望使用的署名与链接。

本项目由 JyiDeng 发起，使用 AI 辅助整理、写作、编程和测试。讲义、练习、红蓝按钮教学数据和网站由本项目独立制作。历史数据和模拟结果取自下列研究，相关研究团队没有参与课程编写。

## 可以回到哪些原始材料

1. **亲自练习与技能形成**。Judy Hanwen Shen 和 Alex Tamkin 的 [How AI Impacts Skill Formation](https://arxiv.org/abs/2601.20245) 研究了初次接触 Python 异步编程库 Trio 的开发者。第三章与教学案例一使用[论文主实验](https://arxiv.org/html/2601.20245v1#S5.SS2)的样本数、测验分差和时间比较。该实验没有直接比较本课程介绍的交接办法。
2. **何时推迟工作**。Zhiyang Liu 和 Rui Zheng 的 [The Big Sleep Theory](https://arxiv.org/abs/2612.38354) 讨论模型进步、已有工作的复用和项目启动时机。第二章和第五章介绍其研究问题和历史价格模拟的假设。[数据说明](DATA.md)记录了附表 7、8、9 的改动和上游出处。十天项目和第四天更新的例子由本课程另行构造。论文作者与目录图作者之间的关系尚无证据可查。
3. **分配研究任务**。Claude Academy 的 [AI Fluency for Scientists](https://academy.claude.com/courses/ai-fluency-for-scientists) 提供科研场景练习。可以对照[第 17 课](https://academy.claude.com/courses/ai-fluency-for-scientists/decide-roles-for-you-and-the-ai)讨论研究者在哪一步参与。
4. **评估版本更新**。上述课程的[第 37 课](https://academy.claude.com/courses/ai-fluency-for-scientists/build-a-small-benchmark)与[第 39 课](https://academy.claude.com/courses/ai-fluency-for-scientists/decide-what-each-score-would-change)分别介绍怎样用自己的任务测试模型，以及怎样预先约定何种结果会改变做法。
5. **让任务可以暂停**。LangChain Academy 的 [LangGraph Essentials](https://academy.langchain.com/courses/langgraph-essentials-python) 第 5 讲介绍程序如何中断并让人参与。第四章可独立学习，无需安装这个框架。

## 哪些数字属于教学情境

红蓝按钮、作业用时、更新概率、计算预算、故障记录和盲审案例均为教学构造。数据文件记录的是预设回答，不对应任何厂商的测评，也没有使用私人实验记录。课程没有给出医学上的睡眠建议。

## 如何署名

例如可以写成下面这段话，并把末句换成你的实际改动。

> 本材料改编自 JyiDeng 与贡献者的[《大眠理论》](https://github.com/JyiDeng/Big-Sleep-Course-101)，原讲义采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)。本次改编将视频测试换成了文献审阅任务。

课程授予的许可仅适用于有权授权的内容。引用的原论文、第三方课程、图像和各方标识按各自的条件使用。代码许可请见 [MIT 全文](LICENSE-CODE)。

## 从目录图的构思到十章读物

原图把等待写成了五组情境。下面列出每组引发的四个问题和新版的阅读位置。

|原图启发的问题|新版阅读位置|
|---|---|
|什么时候值得停一下？学习、委托和休息有什么区别？模型升级怎样计时？立项后谁会受影响？|[第一章](reading/01-idea.md)|
|自己进步多快？模型进步多快？两者怎么比较？何时值得推迟开工？|[第二章](reading/02-sources.md)、[第三章](reading/03-school.md)与[第五章](reading/05-timing.md)|
|怎样拆分任务？什么时候适合并行？人可以何时离开？遇到授权怎么办？|[第七章](reading/07-prepare.md)与[第八章](reading/08-agents.md)|
|大版本、小更新、只能预约和临时催交分别怎样处理？|[第九章](reading/09-updates.md)|
|怎样记录观察、解释改题、做口头报告和独立答辩？|[第十章](reading/10-results.md)|

[第四章](reading/04-work.md)和[第六章](reading/06-career.md)额外讨论刚入职时的学习、职业选择和社会影响。
