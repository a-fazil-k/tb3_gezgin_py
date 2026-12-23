from glob import glob
import os
from setuptools import find_packages, setup

package_name = 'tb3_gezgin_py'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='afazilk',
    maintainer_email='f241229057@ktun.edu.tr',
    description='ROS 2 Humble ve Nav2 ile TurtleBot3 bes noktaya otonom gezinme paketi.',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'gezgin = tb3_gezgin_py.gezgin:main',
        ],
    },
)
