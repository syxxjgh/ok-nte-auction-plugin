# ok-nte-auction-plugin

仅个人自用的《异环》自动拍卖(`AutoBidAuctionTask`)独立插件, 配合官方原版 `BnanZ0/ok-nte` 的插件系统使用, 无需再维护完整 fork 或执行 PyInstaller 打包。

> 说明: 本仓库未提交至官方插件目录, 仅用于个人安装与通过 GitHub Release 更新。

## 安装方式(官方原版 `ok-nte`)

1. **推荐(支持一键检查更新)**: 打开 `ok-nte` 的 **插件(Plugins)** 页面 -> 点击 **Add from GitHub** -> 输入 `syxxjgh/ok-nte-auction-plugin` -> 安装后重启应用。
2. **离线安装**: 下载 Release 中的 `auto_bid_auction.okscript`, 或在本地打包后, 在 **插件(Plugins)** 页面点击 **Add from ZIP** 选择该文件导入并重启应用。

## 注意事项

- **不要与带内置拍卖的旧 fork 同时启用**, 请先换用官方原版 `BnanZ0/ok-nte` 再安装本插件。
- 任务配置存储文件名保持不变, 可直接沿用原有 `configs/AutoBidAuctionTask.json`。
- 任务已固定归属主「任务」页的 `都市闲趣` 分组, 不单独占用左侧导航栏。
- 本插件运行时依赖宿主主程序提供 `src.tasks.BaseNTETask`、`src.tasks.NTEOneTimeTask`、`src.scene.PositionMap`、`src.utils.clock`、`src.utils.image_utils`。若未来官方修改上述接口, 只需在本仓库适配并推送新 `v*` tag 重新发布即可。

## 本地打包与测试

在拥有 `ok-nte` 源码与虚拟环境的情况下:

```powershell
# 打包 .okscript
d:\code\ok-nte\.venv\Scripts\python.exe scripts\build_plugin.py --version 1.0.1

# 运行测试
$env:PYTHONPATH = "d:\code\ok-nte"
d:\code\ok-nte\.venv\Scripts\python.exe -m unittest discover -s tests -p "Test*.py" -v
```
