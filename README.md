# Alien Invasion
《Python 编程：从入门到实践》综合实践项目，Pygame 射击小游戏

## 功能说明
- 飞船左右移动、发射子弹
- 外星人群自动移动，外星人碰撞飞船或者抵达屏幕底部，游戏结束
- 计分系统，随着得分提高，游戏难度逐步上升
- 支持重新开始游戏

## 技术栈
- Python
- pygame-ce

## 项目预览
![游戏截图](assets/screenshot.png)

## 本地运行
1. 克隆仓库
```bash
git clone https://github.com/xiaxiakong-coder/alien-invasion.git
cd alien-invasion
```

2. 创建并激活虚拟环境（Mac）

```
python3 -m venv .venv
source .venv/bin/activate
```

3. 安装依赖

```
pip install -r requirements.txt
```

4. 启动游戏

```
python alien_invasion.py
```
