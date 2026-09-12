from setuptools import find_packages, setup

package_name = "robot_cat_teleop"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    # meow.py resolves the clip relative to its own file, so the wav has to
    # land inside the installed package, not in share/.
    package_data={package_name: ["sounds/*.wav"]},
    include_package_data=True,
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Sebastian Syska",
    maintainer_email="syskas01@stepstone.com",
    description="Keyboard, voice and safe local-AI control for the robot cat.",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "keyboard_teleop = robot_cat_teleop.keyboard_teleop:main",
            "voice_brain = robot_cat_teleop.voice_brain:main",
        ],
    },
)
