#!/usr/bin/env python3
"""TurtleBot3 Nav2 ile haritada 5 farkli noktaya sirayla gezinme dugumu."""

import math
import time

from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy
from rclpy.duration import Duration


def pose_olustur(navigator: BasicNavigator, x: float, y: float, yaw: float) -> PoseStamped:
    """Harita cercevesinde (map) PoseStamped mesaji olusturur."""
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.position.z = 0.0
    pose.pose.orientation.x = 0.0
    pose.pose.orientation.y = 0.0
    pose.pose.orientation.z = math.sin(float(yaw) / 2.0)
    pose.pose.orientation.w = math.cos(float(yaw) / 2.0)
    return pose


def sonuc_metni(sonuc: TaskResult) -> tuple[str, str]:
    """TaskResult degerini kod ve aciklayici Turkce metne donusturur."""
    if sonuc == TaskResult.SUCCEEDED:
        return 'SUCCEEDED', 'Hedefe basariyla ulasildi.'
    if sonuc == TaskResult.CANCELED:
        return 'CANCELED', 'Hedefe gitme gorevi iptal edildi.'
    if sonuc == TaskResult.FAILED:
        return 'FAILED', 'Hedefe ulasilamadi (gorev basarisiz).'
    return 'UNKNOWN', f'Bilinmeyen sonuc kodu alindi ({sonuc}).'


def main(args=None):
    rclpy.init(args=args)
    navigator = BasicNavigator(node_name='gezgin')
    logger = navigator.get_logger()

    # Parametreleri tanimla ve oku (config/noktalar.yaml uzerinden yuklenir)
    navigator.declare_parameter('baslangic', [0.0, 0.0, 0.0])
    varsayilan_noktalar = [
        [1.45, -1.28, 0.0],
        [3.80, -0.03, 1.57],
        [3.80, 1.12, 2.35],
        [2.00, 2.42, 3.14],
        [0.25, 1.17, -1.57],
    ]
    for idx, varsayilan in enumerate(varsayilan_noktalar, start=1):
        navigator.declare_parameter(f'nokta_{idx}', varsayilan)

    baslangic = list(navigator.get_parameter('baslangic').value)
    hedef_noktalar = [
        list(navigator.get_parameter(f'nokta_{idx}').value)
        for idx in range(1, 6)
    ]

    # Simülasyon saati aktifse /clock mesajinin gelmesini bekle
    if navigator.get_parameter('use_sim_time').value:
        logger.info('Simulasyon saati (/clock) bekleniyor...')
        bekleme_baslangic = time.time()
        while navigator.get_clock().now().nanoseconds == 0 and (time.time() - bekleme_baslangic) < 15.0:
            rclpy.spin_once(navigator, timeout_sec=0.1)

    logger.info(
        f'Baslangic konumu ayarlaniyor: x={baslangic[0]:.2f}, '
        f'y={baslangic[1]:.2f}, yaw={baslangic[2]:.2f} rad'
    )
    baslangic_pose = pose_olustur(navigator, baslangic[0], baslangic[1], baslangic[2])
    navigator.setInitialPose(baslangic_pose)

    logger.info('Nav2 sisteminin aktif olmasi bekleniyor...')
    navigator.waitUntilNav2Active()
    logger.info('Nav2 aktif! 5 noktali gezinme gorevi baslatiliyor.')

    sonuclar = []
    try:
        for idx, nokta in enumerate(hedef_noktalar, start=1):
            x, y, yaw = float(nokta[0]), float(nokta[1]), float(nokta[2])
            logger.info(
                f'--- [Nokta {idx}/5] Hedef gonderiliyor: '
                f'x={x:.2f}, y={y:.2f}, yaw={yaw:.2f} rad ---'
            )

            hedef_pose = pose_olustur(navigator, x, y, yaw)
            navigator.goToPose(hedef_pose)

            son_log_zamani = time.time()
            while not navigator.isTaskComplete():
                feedback = navigator.getFeedback()
                if feedback is not None and (time.time() - son_log_zamani) >= 3.0:
                    son_log_zamani = time.time()
                    kalan_mesafe = getattr(feedback, 'distance_remaining', None)
                    kalan_sure = getattr(feedback, 'estimated_time_remaining', None)
                    if kalan_mesafe is not None:
                        if kalan_sure is not None:
                            sure_sn = Duration.from_msg(kalan_sure).nanoseconds / 1e9
                            logger.info(
                                f'[Nokta {idx}/5] Ilerleme: kalan mesafe={kalan_mesafe:.2f} m, '
                                f'tahmini kalan sure={sure_sn:.1f} sn'
                            )
                        else:
                            logger.info(
                                f'[Nokta {idx}/5] Ilerleme: kalan mesafe={kalan_mesafe:.2f} m'
                            )

            sonuc = navigator.getResult()
            kod, aciklama = sonuc_metni(sonuc)
            sonuclar.append((idx, x, y, yaw, kod))

            if sonuc == TaskResult.SUCCEEDED:
                logger.info(
                    f'[Nokta {idx}/5] SONUC: {kod} - {aciklama} '
                    f'(x={x:.2f}, y={y:.2f}, yaw={yaw:.2f})'
                )
            elif sonuc == TaskResult.CANCELED:
                logger.warning(
                    f'[Nokta {idx}/5] SONUC: {kod} - {aciklama} '
                    f'(x={x:.2f}, y={y:.2f}, yaw={yaw:.2f})'
                )
            else:
                logger.error(
                    f'[Nokta {idx}/5] SONUC: {kod} - {aciklama} '
                    f'(x={x:.2f}, y={y:.2f}, yaw={yaw:.2f})'
                )

        basarili_sayisi = sum(1 for item in sonuclar if item[4] == 'SUCCEEDED')
        logger.info('================ GOREV OZETI ================')
        for idx, x, y, yaw, kod in sonuclar:
            logger.info(f'  Nokta {idx}: ({x:.2f}, {y:.2f}, {yaw:.2f}) -> {kod}')
        logger.info(f'Toplam basarili nokta: {basarili_sayisi}/{len(sonuclar)}')
        logger.info('=============================================')
    except KeyboardInterrupt:
        logger.warning('Kullanici tarafindan durduruldu (KeyboardInterrupt).')
    finally:
        navigator.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
