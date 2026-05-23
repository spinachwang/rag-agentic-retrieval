# CLAUDE.md

## 项目概述

这是一个 RAG (Retrieval-Augmented Generation) 智能检索系统，使用多数据源融合检索能力。

## 关键警示

### 🚨 危险操作禁止执行

**昨天的事故（2026-05-22）：**

使用 `git-filter-repo` 破坏性地重写了 git 历史，把包含所有代码的 commit 都抹掉了，而且本地没有远程可以恢复。**这是一个不可挽回的错误。**

**禁止在当前项目执行的操作：**
- `git filter-repo` — 绝对禁止
- `git filter-branch` — 绝对禁止
- 任何重写 git 历史命令 — 绝对禁止
- `git push --force` — 除非明确知道自己在做什么且有远程备份
- `git reset --hard` — 除非有未提交的更改不需要保留
- `git rebase` — 除非明确知道自己在做什么

**恢复操作的安全做法：**
- 在执行任何历史重写操作前，务必确保有远程仓库可以恢复
- 优先使用 `git clone` 而非本地初始化新仓库
- 任何 git 破坏性操作前，先创建完整备份：`git bundle create backup.bundle --all`

### 项目规范

- REACT 控制器最大迭代次数：10 次
- 每个迭代包含一个 REASONING 和一个 ACTION
- 模型使用 MiniMax API

## 开发指南

详见 `docs/` 目录下的文档。