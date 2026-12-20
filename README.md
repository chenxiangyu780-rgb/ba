# 抖音作品保存 · iPhone 快捷指令

保存普通视频或图集可选 **V3**。如果希望将图文中的实况片段存成 MP4，请选 **V5**。V5 需要在 Safari 中播放实况，再从分享菜单运行一次。当前还没有仅靠剪贴板就能直接保存实况视频的版本。

## 安装

在 iPhone 上点下表的下载链接，下载后用「文件」打开 `.shortcut`，检查动作并点「添加快捷指令」。首次运行时，按需允许读取剪贴板、访问相关网站和添加到「照片」。

| 版本 | 适用场景 | 已签名文件 | 源码 |
| --- | --- | --- | --- |
| V5 | 实况转 MP4，找不到可读视频时停止，不保存静态图 | [DouyinLive5](https://raw.githubusercontent.com/chenxiangyu780-rgb/ba/main/outputs/DouyinLive5.shortcut) | [v5.cherri](work/v5.cherri) |
| V4 | 实况识别实验版，部分图文只会保存静态照片 | [DouyinSave4](https://raw.githubusercontent.com/chenxiangyu780-rgb/ba/main/outputs/DouyinSave4.shortcut) | [v4.cherri](work/v4.cherri) |
| V3 | 普通视频和静态图集 | [DouyinSave3](https://raw.githubusercontent.com/chenxiangyu780-rgb/ba/main/outputs/DouyinSave3.shortcut) | [v3.cherri](work/v3.cherri) |
| V2 | 普通视频，增加分享页解析方式 | [DouyinSave2](https://raw.githubusercontent.com/chenxiangyu780-rgb/ba/main/outputs/DouyinSave2.shortcut) | [v2.cherri](work/v2.cherri) |
| V1 | 早期视频版 | [DouyinSave](https://raw.githubusercontent.com/chenxiangyu780-rgb/ba/main/outputs/DouyinSave.shortcut) | [mobile.cherri](work/mobile.cherri) |

### V5 扫码下载

<img src="outputs/DouyinLive5-GitHub.png" alt="扫码从 GitHub 下载 DouyinLive5" width="240">

二维码指向本仓库 main 分支中的 V5 文件。扫码后可能还需确认下载并打开文件。[原版二维码](outputs/) 指向 Cherri Playground，链接可能过期。

## 使用

**普通视频和图集**　在抖音点「分享 → 复制链接」，再运行 DouyinSave3。复制的文案中只保留一条作品链接。

**实况转视频**

1. 复制抖音图文分享链接，运行 DouyinLive5。它会把网页版地址写入剪贴板，并尝试打开 Safari。若没有跳转，可手动粘贴地址。
2. 在 Safari 的页面菜单选择「请求桌面网站」，滑到目标实况，确认画面正在播放。
3. 点 Safari 的「分享」，选择 DouyinLive5。首次运行时按系统提示允许网页脚本。成功后到「照片」查看 MP4。保存其他片段时切换到相应画面，再次分享。

如果出现「没找到视频」，请确认正在播放目标片段。网页仅提供静态图片或没有可读播放地址时，V5 无法生成视频。输出是独立的 MP4 文件，不保留 Apple 实况照片的配对格式。页面、权限和网络条件可能影响结果，尚未在 iPhone 上完成端到端验证。

请仅保存自己的作品或获授权的内容。快捷指令依赖网页提供的公开媒体，无法去除已嵌入画面的标识。

## 项目文件与测试

- [outputs](outputs/) 存放安装文件和二维码。[早期设置指南](outputs/iPhone设置指南.txt) 和标为「待签名」的原型供手动搭建参考。
- [work](work/) 包含 Cherri 源码、未签名构建、二维码生成脚本和调试工具。部分调试脚本需要自行准备网页样本或访问网络。
- [SHA256SUMS](SHA256SUMS) 列出所有快捷指令和二维码的校验值。测试页面由脚本在临时目录生成，无需真实作品链接或视频。
- [yn6.py](work/yn6.py) 是独立的解析实验。显式指定 `--send-to-ynvan` 并提供链接后，它会将该链接发给第三方 ynvan.com。已发布的快捷指令和离线测试均不调用它。

在仓库根目录运行以下命令。安装依赖需要联网，测试本身可离线执行。

```sh
python -m pip install -r requirements.txt
python test_offline.py
```

测试覆盖文件完整性、分享链接识别、合成图集和视频样例、V5 文件头检查。测试结果不能证明某条在线作品一定可下载。
