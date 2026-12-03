# -*- coding: utf-8 -*-
import json, os
p=os.path.join("1","zhfix","ui_map.json")
m=json.load(open(p,encoding="utf-8"))
add={
"Default (double-click)":"默认（双击）",
"[tutorial] started":"[导览] 已开始",
"[tutorial] stopped":"[导览] 已停止",
"Industrial Farms":"工业农场",
"Create account":"创建账号",
"Shared machine":"共享机器",
"Plan together":"共同规划",
"Publishing...":"发布中...",
"Signing in...":"登录中...",
"Upgrade slots":"升级槽位",
"Crop Managers":"作物管理器",
"Crop Manager":"作物管理器",
"Searching...":"搜索中...",
"Solve failed":"求解失败",
"Thickness...":"粗细...",
"Creating...":"创建中...",
"Delete task":"删除任务",
"Task board ":"任务板 ",
"Unassign me":"取消指派给我",
"Update post":"更新帖子",
"Updating...":"更新中...",
"Fluid Tank":"流体储罐",
" Coil Block":" 线圈方块",
" L/s steam ":" L/s 蒸汽 ",
"Dimension ":"维度 ",
"Always infernal":"始终为狱火",
"Could not ":"无法 ",
"Click to open it in your planner":"点击在你的规划器中打开",
}
m.update(add)
json.dump(m, open(p,"w",encoding="utf-8"), ensure_ascii=False, indent=2, sort_keys=True)
print(len(m))
