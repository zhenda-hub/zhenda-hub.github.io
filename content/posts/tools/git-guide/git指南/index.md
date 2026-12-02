+++
title = 'Git资源'
subtitle = ""
date = 2024-01-08T23:37:30+08:00
draft = false
toc = true
tags = ['git']
featureimage = "featured.webp"
+++
## 官方文档

<https://git-scm.com/book/zh/v2>

## git 重要概念

- commit
    - 以 commit 节点为根基, 记录历史, 当前 commit 为 HEAD
- branch
    - 分支实际上是可移动的指针, 代表一系列commit
    - 用于并行开发
    - 创建删除非常轻量
- 代码仓库
    - 远程仓库
        - 部署在服务器中，供用户访问
    - 本地仓库
        - 信息都存放在 **.git文件夹** 里面， **.git文件夹** 所在的文件夹就是仓库

## git 远程仓库平台

- github
    - 最强大的国际git平台，海量的优秀仓库
    - actions
        - CICD
    - pages
        - 静态网页部署
        - 编写 md 发布到全网

    - railway
        - 部署 web 项目

- gitlab
    - 支持自建远程仓库
        - https://docs.gitlab.com/ee/update/package/#upgrade-using-the-official-repositories
    - ci/cd

- gitee
    - 国内使用方便
    - CICD
        - 需要自己弄服务器

## 大体流程

![流程图](imgs/git-liucheng.jpg)

- 工作区
- 本地仓库
- 远程仓库

## git 使用方法

### 基础使用

使用前提:
**安装 -> 配置 -> 远程仓库 -> 本地仓库**

#### 安装

...

#### 配置个人信息

~/.gitconfig

```bash
# 查看 git 信息
git config -l
# 编辑个人信息来显示提交记录
git config --global user.name "Your Name"
git config --global user.email "Your Email"
git config --global pull.rebase false
# 禁止git改换行, (win, linux 换行符不同)
git config --global core.autocrlf false
# 多系统配置
git config --global core.autocrlf input # linux
git config --global core.autocrlf true # windows
# 防止中文乱码！！！禁止git对非 ASCII 转义
git config --global core.quotepath false

# 撤销修改
git config --global --unset core.quotepath
```

#### 远程仓库

最好使用英文，方便国际化仓库

主要 md 文件

- README.md 介绍项目
- CHANGELOG.md 更新日志
- CODE_OF_CONDUCT.md 代码准则
- CONTRIBUTING.md 贡献指南

##### .gitignore

作用: 设置忽略跟踪的文件或文件夹

.gitignore文件编辑的规则:

```bash
# 忽略.log 结尾的文件
*.log
# 忽略.vscode文件夹
.vscode/
# 多级目录下的 config
**/config
# 只忽略根目录下的 fd
/fd/
```

命令

```bash
# 查看是否被忽略
git check-ignore -v 文件
# 删除远程仓库
git rm-r -cached 文件名
```

#### 本地仓库

获得本地仓库

```bash
# 克隆
git clone 远程的 ssh
# 初始化!!!!!!!!!!!!!
git init
git remote add origin sshxxx
git push --set-upstream origin main
```

使用流程:
**pull dev -> new分支 -> 编辑 -> add -> commit -> push**

#### branch

**一个功能: 一个branch, 多个commit**

```bash
# 默认分支命名:
main  # 分支保护, 稳定可发布的分支
dev
origin/xxx-bbb # 远程分支的默认名称是 origin

# 自定义分支名:
feature/xxx-bbb
debug/xxx-bbb
refactor/xxx-bbb
docs/xxx-bbb
tests/xxx-bbb

backup/xxx-bbb
tmp/xxx-bbb
```

pull request: 开发分支发起对主分支的合并请求

远程和本地关联

```bash
# 查看关联
git remote -v
# 关联
git remote add origin 远程的 ssh
# 取消关联
git remote rm origin
# 直接设置
git remote set-url origin xxx
```

切换自己的分支写代码

```bash
git checkout dev
git pull
git checkout -b xxx/xxx_branch
```

#### commit

```bash
git add demo.py
git commit -m "add: demo.py"
git push
```

#### git diff

```bash
# 比较文件内容
git diff
git diff commitidxxx -- ./path1/path2/xxx.py

# 查看commit

# e y 上下 , q 退出
git config --global alias.lg "log --oneline --graph --decorate --all"
git lg


git show --stat commmitid
git show commmitid

git reflog branch_name
```

#### 撤销

```bash

# 撤销工作区的文件
git checkout xxx.py
# 撤销指定文件的add状态
git reset xxx.py
# 撤销add -> 0
git reset
# 撤销 commit -> add
git reset --soft id
# 撤销 commit -> 0
git reset --hard id
```

### 进阶使用

```bash
# 本地feature1分支, 同步 远程dev分支 的最新更改
git pull --rebase origin dev
```

#### 开发了一半

```bash
git stash && git stash drop
git stash save 'xxx'
git stash pop
git stash list
git stash clear
```

#### 指定文件

```bash
# 拉去指定文件
git checkout 分支名 文件名
# 查看指定文件提交历史
git reflog 文件名
# 回退旧版本
git checkout commitid 文件名
# 回到最新版
git checkout HEAD
```

#### tag

tag 很稳定

通常对main分支的commit, 创建 tag

命名规则: v1.0.0-20230525

```bash
# 查所有
git tag
# 查详情
git show tag 名
# 增加
git tag -a 版本名 -m''
# 删除
git tag -d 版本名

# 切换, 和分支一样
git checkout tag 名

# 远程仓库交互
git pull --tags
git push --tags
```

### 保持完美提交的方法

提交格式

功能（作用域）：描述

功能:

| 功能名称 | 含义       |
| -------- | ---------- |
| refactor | 重构       |
| fix      | 改功能     |
| revert   | 撤销提交   |
| feat     | 新功能     |
| test     | 测试       |
| docs     | 文档       |
| ci       | ci流水线   |
| xx!      | 表示不兼容 |

个人使用

- add： xxx
- delete： xxx
- update

#### 相关命令

```bash

# git rebase 整理 本地commit
git rebase -i commitid
git rebase -i HEAD~3

git rebase --continue
git rebase --abort
git rebase --skip
```

```vim
pick 2a923b73 fix: conf
pick b5b06654 remove: entrypoint.sh

# Rebase 5aa07cc4..b5b06654 onto 5aa07cc4 (2 commands)
#
# Commands:
# p, pick <commit> = use commit
# r, reword <commit> = use commit, but edit the commit message
# e, edit <commit> = use commit, but stop for amending
# s, squash <commit> = use commit, but meld into previous commit
# f, fixup [-C | -c] <commit> = like "squash" but keep only the previous
#                    commit's log message, unless -C is used, in which case
#                    keep only this commit's message; -c is same as -C but
#                    opens the editor
# x, exec <command> = run command (the rest of the line) using shell
# b, break = stop here (continue rebase later with 'git rebase --continue')
# d, drop <commit> = remove commit
# l, label <label> = label current HEAD with a name
# t, reset <label> = reset HEAD to a label
# m, merge [-C <commit> | -c <commit>] <label> [# <oneline>]
# .       create a merge commit using the original merge commit's
# .       message (or the oneline, if no original merge commit was
# .       specified); use -c <commit> to reword the commit message
#
# These lines can be re-ordered; they are executed from top to bottom.
#
# If you remove a line here THAT COMMIT WILL BE LOST.
#
# However, if you remove everything, the rebase will be aborted.
```

```bash
# 修改上次commit
git commit --amend -m ""

# 撤销提交记录
git reset --hard xxx
git push -f

# 空提交, 为了触发自动化动作
git commit -m "retrigger checks" --allow-empty
```

#### cherry-pick 合并特定commit

```bash
git checkout main
git cherry-pick commitidxxxx
# 有冲突
git add xxx
git cherry-pick --continue
# 取消 operation
git cherry-pick --abort
# skip patch
git cherry-pick --skip
```

## 其他

### 子模块

使用场景: 一个仓库内嵌套另一个仓库，需要维护好总的仓库

作用: 管理好嵌套结构

标志文件: .gitmodules

命令:

```bash
# 一次性 clone 包括子仓库的主仓库
git clone --recurse sshxxxx
# 查看状态
git submodule status
# 详细状态
git submodule summary
# 添加
git submodule add sshxxx <not existed path>
# 删除
git submodule remove <path>
# 批量更新
git submodule update --remote
#
git submodule init
# 对子模块批量操作
git submodule foreach 命令
# 对子模块批量操作
git submodule update --remote --rebase
```

### ci/cd

- 概念
    - 自动测试/自动部署
- 实现原理
    - 使用命令自动化执行任务
- 流程
    - 工具
        - travis ci
        - github
            - actions
                - 自动推送
        - gitee
        - gitlab
    - 配置文件
    - 触发条件
        - 提交代码
        - 定时
- ci
    - 开发和代码前通过测试用例
    - yaml
        - stages
        - beforescript
            - stage
            - script
                - test1
                - test2
            - tags
            - artifacts
                - when
                    - on_success
                    - always
                - paths
            - allow_failure
            - retry
                - 2
            - only
- cd
    - 推送部署
        - 服务器
        - 第三方平台
    - 回滚

### 使用ssh, 免密码访问

1. 创建密钥

```bash
# 生成 sshkey
ssh-keygen -t rsa
# 查看 pubkey
cat ~/.ssh/id_rsa.pub

# 测试连接
ssh -T git@github.com

```

2. 添加 ssh 公钥 (pub) 到代码仓库 github 或 其他平台

SSH 默认使用端口 22, 如果网络阻止访问(报错为 connection closed by xxx.xxx.xxx.xxx port 22), 可以改为 443

~/.ssh/config

```plaintext
Host github.com
    Hostname ssh.github.com
    Port 443
```

验证

```
ssh -T git@github.com
```

#### 配置成功, 还是不能clone

```bash
# 检查全局配置
git config --global --get-regexp url
# 可能有一下内容:
# url.https://github.com/.insteadof ssh://git@github.com/
# url.https://github.com/.insteadof git@github.com:

# 清除
git config --global --unset-all url.https://github.com/.insteadof
# 再次检查
git config --global --get-regexp url
```




### Git Large File Storage

<https://git-lfs.com/>

```bash
Examples
--------

To get started with Git LFS, the following commands can be used.

. Setup Git LFS on your system. You only have to do this once per user
account:
+

git lfs install

. Choose the type of files you want to track, for examples all ISO
images, with git lfs track:
+

git lfs track "*.iso"

. The above stores this information in gitattributes(5) files, so that
file needs to be added to the repository:
+

git add .gitattributes

. Commit, push and work with the files normally:
+

git add file.iso
git commit -m "Add disk image"
git push
```

### 参与开源项目

- 提交 issue
- 提交代码
    - fork
    - 在分支编写代码
    - pull request
- 检查代码
    - review pr

### GitHub 仓库重命名

1. 在 GitHub 上重命名仓库：
    - 访问 `https://github.com/yourusername/my-agent/settings`
    - Repository name 改为 `book-rag`

2. 更新本地仓库：
    ```bash
    git remote set-url origin git@github.com:yourusername/book-rag.git
    git push -u origin main
    ```

### github 工具

顺手记的几个站点：deepwiki.com、gitingest.com（读仓库源码、生成索引，比翻源码快）。

#### 装 git 配 ssh

装完先配密钥，之后 pull / push 不用输密码：

```bash
ssh-keygen -t rsa -C '你的邮箱地址'
```

生成的公钥 `id_rsa.pub` 全文粘到 GitHub 的 Settings → SSH and GPG keys。

#### 建远程仓库

仓库名用小写字母加中横线。建仓时选一个开源协议，选不准就看这张图：

{{< figure src="imgs/licenses.jpg" alt="常见开源协议" caption="常见开源协议" >}}

建完回到本地，克隆和初始化二选一：

```bash
# 克隆已有仓库
git clone 远程的 ssh

# 或者：本地目录直接初始化
git remote add origin sshxxx
git push --set-upstream origin main
```

#### 关联多个远程仓库（fork）

fork 是拿到别人仓库的副本；改完发 pull request 让别人合并。

```bash
git remote -v                         # 查当前远程
git remote add upstream xxxx          # 添加上游仓库
git remote set-url upstream xxxx      # 改上游地址
git remote remove upstream            # 删上游
git fetch upstream                    # 拉上游代码
git pull upstream dev
```

#### 看改动、提交、撤回

```bash
git status                      # 暂存区状态
git diff                        # 工作区 vs 暂存区
git diff --cached               # 暂存区 vs 本地仓库
git diff 分支1 分支2 --stat      # 比较两个分支
git diff commitid1 commitid2    # 比较两个 commit

git add .                       # 所有文件
git add 文件名
git commit -am ''               # 已 add 过的文件，不用再次 add
git commit --amend -m ""        # commit 写错了，重新提交
git revert id1 id2              # 撤销远程提交
```

删除文件分两种，只从索引里删还是连本地一起删：

```bash
git rm -r --cached .      # 远程仓库多传了，从索引删掉，本地保留
git rm --cached 文件
git rm -f 文件名          # 本地也删
```

撤销按影响范围从小到大：

```bash
git checkout -- .         # 丢掉工作区改动
git checkout -- 文件名
git reset                 # 撤销 add，改动回到工作区
git reset --soft id       # 撤销 commit，改动回到暂存区
git reset --hard id       # 撤销 commit，改动全丢
git reflog 分支名         # 按分支查历史，越往下越老
```

#### 推送与拉取

```bash
git pull origin 远程分支
git pull --rebase origin 远程分支
git push origin 远程分支
git push --force          # 强制推送 reset 之后的代码
git config --global push.default simple
```

`-u` 表示把当前分支绑成默认远程分支。冲突时要么改完代码重新提交，要么 `git rebase --skip`。

#### 分支

master 对外发布，dev 上写好了再合进 master，其余按功能或问题单独开，合入后删掉。

查看：

```bash
git branch                # 本地分支（q 退出）
git branch -r             # 远程分支
git branch -a             # 本地 + 远程
git branch -vv            # 分支映射关系
git remote prune origin   # 清理已不存在的远程分支
```

创建与绑定：

```bash
git branch 分支名                        # 在当前分支基础上建
git checkout -b 分支名                   # 建并切换
git push -u origin 分支名                # 建远程分支并绑定
git branch -u origin/xxx xxx             # 绑定本地与远程
git branch --set-upstream-to=origin/main main
```

远程已有分支时，`git fetch` 之后二选一：

```bash
git checkout 同名分支名
git checkout -b 本地分支 origin/远程分支
```

切换、合并、删除：

```bash
git checkout 想切换的分支
git merge 本地或远程分支名
git rebase
git branch -d 分支名        # 删本地分支
git push origin -d 分支名   # 删远程分支
```

> 合并前必须拉最新代码，否则冲突不断。

## 文件类型

- 结构化数据: 格式固定、易于查询和存储的数据，通常以**行列的形式**存储在关系型数据库（RDBMS）或表格中
- 半结构化数据: 介于结构化和非结构化数据之间，具有一定的组织结构但不完全符合传统的关系型数据库模式。常见的半结构化数据格式包括 **JSON、XML 和 YAML**。
- 非结构化数据: 如**文本、图像、音频和视频**等，通常**没有固定的格式或模式**，难以直接存储在传统的关系型数据库中。

### git平台中, 常见的软件安装包

| 文件名示例    | 平台（系统） | 架构 / 适配设备              | 说明                                   | 推荐 |
| ------------- | ------------ | ---------------------------- | -------------------------------------- | ---- |
| .dmg          | macOS        | x64：Intel / arm64：M1/M2/M3 | Mac 安装包，双击安装即可               |      |
| .dmg.blockmap |              |                              | 自动更新                               | O    |
| .rpm          | Linux        | x64, arm64, armv7l           | 适用于 Fedora / RedHat 系 `.rpm`包     |      |
| .deb          |              |                              | Debian/Ubuntu 系统使用的 `.deb` 包     |      |
| .pacman       |              |                              | Arch Linux / Manjaro 专用 `.pacman` 包 |      |
| .AppImage     |              |                              | 通用 Linux `可执行包`，免安装          | O    |
| .Setup.exe    | Windows      | x64, x86, arm64, win7        | 安装包                                 |      |
| .blockmap     |              |                              | 支持自动更新                           | O    |
| .7z           |              |                              | 绿色版压缩包（无需安装，解压即用）     | O    |

### 文件压缩

为什么会压缩?

图片、音频和视频文件往往包含大量的数据。如果不进行压缩，存储和传输这些文件将变得非常困难
压缩可以减少文件大小，使得音频更容易存储(节省大量空间)和传输(提高传输效率)

不同文件的压缩

对于文本文件，无损压缩是常见的，因为任何数据的丢失都可能导致信息意义的改变。
而对于多媒体文件，有时可以使用有损压缩，因为人眼或人耳可能不会察觉到细微的质量损失，从而可以在可接受的范围内大幅减少文件大小。

压缩分类

| 压缩类型 | 定义                                                   | 优点                           | 缺点                                     | 适用场景                                                 |
| -------- | ------------------------------------------------------ | ------------------------------ | ---------------------------------------- | -------------------------------------------------------- |
| 有损压缩 | 压缩过程中会丢失一些数据，但通常对最终用户体验影响不大 | 文件大小显著减小               | 无法完全恢复原始数据，可能有一定质量损失 | 图片（如JPEG）、音频（如MP3）、视频（如H.264）           |
| 无损压缩 | 压缩过程中不丢失任何数据，可以完全恢复原始文件         | 文件大小有所减小，且无质量损失 | 压缩率相对较低，文件大小减小不明显       | 文本文件（如ZIP）、某些图片格式（如PNG）、音频（如FLAC） |
| 不压缩   | 文件未经压缩，保留所有原始数据                         | 无质量损失，数据完整           | 文件大小较大，占用更多存储空间和带宽     | 专业音频处理（如PCM）、某些图片格式（如BMP）             |

### 文本

| 文本格式                  | 文件扩展名 | 描述                                         | 用途                     | 兼容性                               |
| ------------------------- | ---------- | -------------------------------------------- | ------------------------ | ------------------------------------ |
| plain text                | .txt       | 纯文本，无格式信息                           | 文本编辑、数据存储       | 极高，所有文本编辑器                 |
| Rich Text Format          | .rtf       | 富文本格式，包含格式信息                     | 文本编辑、跨平台文档交换 | 高，多数文本编辑器                   |
| Microsoft Word            | .doc/.docx | Word文档格式，包含格式和对象                 | 文档编辑、排版           | 高，Microsoft Word及兼容软件         |
| OpenDocument Text         | .odt       | 开放文档格式，包含格式和对象                 | 文档编辑、排版           | 较高，OpenOffice、LibreOffice等      |
| Portable Document Format  | .pdf       | 用于文档交换的格式，保留格式和布局           | 文档展示、打印           | 极高，Adobe Reader及多数浏览器       |
| Markdown                  | .md        | 轻量级标记语言，转换为HTML                   | 文档编写、博客           | 较高，Markdown编辑器及部分文本编辑器 |
| LaTeX                     | .tex       | 排版系统，用于学术文档                       | 学术写作、复杂排版       | 较高，LaTeX编辑器                    |
| HyperText Markup Language | .html/.htm | 超文本标记语言，关注数据的表现形式, 用于网页 | 网页制作、显示           | 高，所有网页浏览器                   |
| XML                       | .xml       | 可扩展标记语言,关注数据的结构和内容          | 用于数据存储和传输       | 高                                   |

### 电子书

| 格式     | 全称 / 来源              | 支持设备/软件            | 特点                               | 适用场景         |
| -------- | ------------------------ | ------------------------ | ---------------------------------- | ---------------- |
| **EPUB** | Electronic Publication   | 几乎所有阅读器、APP      | 开放标准，排版灵活，可重排         | 主流通用格式     |
| **MOBI** | Mobipocket (亚马逊收购)  | Kindle（旧版）           | 老 Kindle 格式，功能较简单         | 旧 Kindle 用户   |
| AZW3     | Kindle Format 8          | Kindle                   | MOBI 的升级版，支持更复杂排版      | Kindle 专用      |
| KFX      | Kindle Format 10         | 新 Kindle                | 亚马逊最新格式，支持增强功能       | Kindle 专用      |
| **PDF**  | Portable Document Format | 所有设备                 | 固定版式，保真度高，但不利小屏阅读 | 学术论文、教材   |
| DJVU     | Déjà Vu                  | 部分阅读器/软件支持      | 高压缩率，适合扫描书籍             | 扫描文档、老书   |
| CBR      | Comic Book RAR           | 漫画阅读器（Komga等）    | RAR 打包漫画图片                   | 漫画             |
| CBZ      | Comic Book ZIP           | 漫画阅读器（Komga等）    | ZIP 打包漫画图片                   | 漫画             |
| TXT      | 纯文本                   | 所有设备                 | 无排版，仅文字，极轻量             | 小说原文档、笔记 |
| FB2      | FictionBook              | 部分阅读器（KOReader等） | 基于 XML 的开放格式，东欧常见      | 小众电子书       |

### 图片

| 格式         | 特点                             | 是否支持透明度  | 是否支持动画 | 压缩方式  | 文件大小 | 适用场景                   |
| ------------ | -------------------------------- | --------------- | ------------ | --------- | -------- | -------------------------- |
| **JPEG/JPG** | 广泛使用，支持高质量压缩         | 否              | 否           | 有损      | 小       | 照片、复杂图像             |
| WebP         | 现代格式，支持高质量压缩和透明度 | 是              | 是           | 有损/无损 | 小       | 网页图片、动图             |
| **PNG**      | 支持无损压缩和透明度             | 是              | 否           | 无损      | 中等     | 图标、需要透明背景的图像   |
| BMP          | 位图格式，不压缩或简单压缩       | 否              | 否           | 无损      | 大       | 高质量图像存储（较少使用） |
| SVG          | 矢量图形，基于 XML 描述          | 是              | 否           | 无损      | 小       | 图标、Logo、可缩放图形     |
| GIF          | 支持简单动画和有限颜色           | 是（仅1位透明） | 是           | 无损      | 小       | 动图、简单图形             |
| ICO          | 用于图标文件，支持多分辨率       | 是              | 否           | 无损      | 小       | 网站图标、桌面图标         |
| TIFF/TIF     | 高质量图像存储，常用于印刷       | 是              | 否           | 无损      | 大       | 专业图像处理、印刷         |

### 音频

| 格式    | 特点                                  | 压缩方式  | 音质   | 文件大小 | 兼容性   | 是否含有字幕        |
| ------- | ------------------------------------- | --------- | ------ | -------- | -------- | ------------------- |
| **MP3** | 广泛流行，高压缩比                    | 有损      | 中     | 小       | 高       | 否（需外部LRC文件） |
| AAC     | MP3的继任者，音质更好, 兼容性有待提高 | 有损      | 高     | 较小     | 中至高   | 否（需外部文件）    |
| **OGG** | 开放源代码，音质良好                  | 有损      | 中至高 | 小       | 中       | 是（可包含字幕）    |
| **WAV** | 微软开发，支持多种编码                | 无损/有损 | 高     | 大       | 高       | 否（需外部文件）    |
| WMA     | 微软开发，支持版权保护                | 无损/有损 | 中至高 | 小       | 中       | 否（需外部文件）    |
| AIFF    | 苹果开发，类似WAV                     | 无损/有损 | 高     | 大       | 中       | 否（需外部文件）    |
| ALAC    | 苹果无损格式，音质无损                | 无损      | 高     | 中等     | 中       | 否（需外部文件）    |
| FLAC    | 无损压缩，音质无损                    | 无损      | 高     | 中等     | 中       | 否（需外部文件）    |
| **M4A** | 苹果推广, 基于MP4容器，常用AAC编码    | 无损/有损 | 高     | 较小     | 中至高   | 是（可包含字幕）    |
| PCM     | 专业音频处理、原始音频数据存储        | 无压缩    | 最高   | 最大     | 专用设备 | 否（需外部文件）    |

### 视频

| 格式         | 特点                           | 压缩方式  | 视频质量 | 文件大小 | 兼容性 | 是否含有字幕     |
| ------------ | ------------------------------ | --------- | -------- | -------- | ------ | ---------------- |
| **MP4**      | 广泛使用，支持多种编码         | 有损      | 高       | 较小     | 高     | 是               |
| **WMV .wmv** | 微软开发，适合流媒体           | 有损      | 中至高   | 小       | 中     | 是               |
| WebM         | 开源格式，专为网页优化         | 有损      | 中至高   | 小       | 中     | 是               |
| MPEG         | 数字电视、DVD                  | 有损      | 中等     | 中等     | 广泛   | 否（需外部文件） |
| FLV          | Adobe开发，常用于网络视频      | 有损      | 中       | 小       | 中     | 否（需外部文件） |
| AVCHD        | 专为高清视频设计，常用在摄像机 | 有损      | 高       | 中等     | 中     | 否（需外部文件） |
| 3GP          | 专为移动设备优化               | 有损      | 中       | 小       | 中     | 否（需外部文件） |
| **MKV MKA**  | 开放标准，支持多音轨和字幕     | 无损/有损 | 高       | 中等     | 中     | 是               |
| MOV .mov     | 苹果开发，高质量视频           | 无损/有损 | 高       | 大       | 中     | 是               |
| AVI .avi     | 微软开发，兼容性强             | 无损/有损 | 高       | 大       | 高     | 否（需外部文件） |

### 字幕

- 字幕分离

| 格式           | 特点                                                   | 兼容性           | 支持嵌入元数据（如标题、作者等） |
| -------------- | ------------------------------------------------------ | ---------------- | -------------------------------- |
| WebVTT (.vtt)  | 用于网页视频的字幕文件，支持时间同步、样式和元数据     | 高（现代浏览器） | 是                               |
| **ASS (.ass)** | 高级字幕格式，支持复杂样式、字体、颜色、位置等         | 中               | 是                               |
| SSA (.ssa)     | ASS 的早期版本，功能类似，但兼容性稍差                 | 中               | 是                               |
| SMI (.smi)     | SAMI 字幕格式，主要用于 Windows Media Player，支持样式 | 中               | 是                               |
| JSON (.json)   | 基于 JSON 的字幕格式，适合程序化处理，结构灵活         | 中               | 是                               |
| STL (.stl)     | 用于广播字幕的文件格式，包含丰富的元数据和样式信息     | 专业设备兼容     | 是                               |
| TTML (.ttml)   | 结构化字幕文件，用于多种媒体，支持丰富的样式和元数据   | 较广泛兼容       | 是                               |
| **SRT (.srt)** | 简单文本格式，包含时间轴和字幕内容，不支持样式和元数据 | 高               | 否                               |
| **LRC (.lrc)** | 歌词字幕格式，常用于音乐播放器，结构简单               | 中               | 否                               |
| SUB (.sub)     | MicroDVD 字幕格式，通常与视频文件配合使用，支持帧计时  | 中               | 否                               |
| SBV (.sbv)     | YouTube 使用的字幕格式，类似于 SRT，结构简单           | 中               | 否                               |
| MPL2 (.mpl)    | 简单字幕文件，用于某些媒体播放器，使用帧计时           | 低               | 否                               |
| TXT (.txt)     | 非正式的简单字幕文件，通常用于测试或临时用途           | 低               | 否                               |

- 字幕嵌入

MP3 文件可以通过 ID3v2 标签嵌入歌词信息。

支持两种类型的歌词：

- USLT（Unsynchronized Lyrics）：非同步歌词，仅包含歌词文本。广泛支持
- SYLT（Synchronized Lyrics）：同步歌词，包含时间戳信息，实现歌词与音乐同步显示. 支持较少
