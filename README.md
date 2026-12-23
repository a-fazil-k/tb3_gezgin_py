# tb3_gezgin_py — TurtleBot3 Haritada Beş Noktaya Gezinme

Bu paket, **ROS 2 Humble** üzerinde **TurtleBot3 Burger**, **Gazebo**, **Cartographer SLAM** ve **Nav2 (`nav2_simple_commander`)** kullanılarak hazırlanmış "Haritada Beş Noktaya Gezinme" uygulamasıdır.

## Ödev Özeti

1. `turtlebot3_world` ortamı Cartographer SLAM ile haritalanmış ve `maps/map.pgm` ile `maps/map.yaml` olarak kaydedilmiştir.
2. Harita üzerindeki boş alanlar mesafe dönüşümü (distance transform) ile analiz edilerek duvar ve sütunlardan en az ~0.65 m güvenli mesafede kalan 5 farklı hedef nokta ile başlangıç konumu `config/noktalar.yaml` dosyasına tanımlanmıştır.
3. `tb3_gezgin_py/gezgin.py` düğümü `BasicNavigator` ve `TaskResult` kullanarak başlangıç konumunu (`setInitialPose`) ayarlar, Nav2'nin hazır olmasını (`waitUntilNav2Active`) bekler, 5 hedef noktaya sırayla gider ve her nokta için varış sonucunu (`SUCCEEDED`, `CANCELED`, `FAILED`, `UNKNOWN`) açıklayıcı biçimde terminale yazdırır.

## Hedef Noktalar (`config/noktalar.yaml`)

| Nokta | x (m) | y (m) | yaw (rad) |
| :--- | :---: | :---: | :---: |
| Başlangıç | `0.00` | `0.00` | `0.00` |
| Nokta 1 | `1.45` | `-1.28` | `0.00` |
| Nokta 2 | `3.80` | `-0.03` | `1.57` |
| Nokta 3 | `3.80` | `1.12` | `2.35` |
| Nokta 4 | `2.00` | `2.42` | `3.14` |
| Nokta 5 | `0.25` | `1.17` | `-1.57` |

## Derleme

```bash
cd ~/turtlebot3_ws
source /opt/ros/humble/setup.bash
colcon build --packages-select tb3_gezgin_py --symlink-install
source ~/turtlebot3_ws/install/setup.bash
```

## Çalıştırma

Her adımı ayrı bir terminalde çalıştırın (veya `~/.bashrc` dosyasının kaynak olarak yüklendiğinden ve `TURTLEBOT3_MODEL=burger` olduğundan emin olun):

### 1. Gazebo Simülasyonu

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

### 2. Nav2 ve RViz2

```bash
export TURTLEBOT3_MODEL=burger
ros2 launch turtlebot3_navigation2 navigation2.launch.py \
  use_sim_time:=True \
  map:=$HOME/turtlebot3_ws/src/tb3_gezgin_py/maps/map.yaml
```

### 3. Beş Noktaya Gezinme Düğümü (`gezgin`)

```bash
ros2 run tb3_gezgin_py gezgin \
  --ros-args --params-file ~/turtlebot3_ws/src/tb3_gezgin_py/config/noktalar.yaml
```

## RViz2 Canlı Test Ekran Görüntüsü

Robotun Nav2 ile harita üzerinde global/local costmap ve planlanan rota çizgisini takip ederken alınmış canlı RViz2 görüntüsü:

![RViz2 Gezinme Ekran Görüntüsü](rviz2.png)

## Paket Yapısı

```text
tb3_gezgin_py/
├── .gitignore
├── README.md
├── rviz2.png
├── package.xml
├── setup.py
├── setup.cfg
├── config/
│   └── noktalar.yaml
├── maps/
│   ├── map.pgm
│   └── map.yaml
├── resource/
│   └── tb3_gezgin_py
└── tb3_gezgin_py/
    ├── __init__.py
    └── gezgin.py
```
