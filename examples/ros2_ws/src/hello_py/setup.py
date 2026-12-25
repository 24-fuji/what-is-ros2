from setuptools import setup

package_name = 'hello_py'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='user',
    maintainer_email='user@example.com',
    description='rclpy のサンプル',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'talker = hello_py.talker:main',
            'listener = hello_py.listener:main',
            'speed_server = hello_py.speed_server:main',
            'speed_client = hello_py.speed_client:main',
            'countdown_server = hello_py.countdown_server:main',
            'countdown_client = hello_py.countdown_client:main',
            'param_node = hello_py.param_node:main',
            'deadlock = hello_py.deadlock:main',
            'tf_broadcaster = hello_py.tf_broadcaster:main',
            'tf_listener = hello_py.tf_listener:main',
        ],
    },
)
