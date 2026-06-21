from setuptools import find_namespace_packages, setup

with open("cli_anything/openmanus/README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="cli-anything-openmanus",
    version="1.0.0",
    author="cli-anything",
    description="A CLI harness for the OpenManus AI Agent framework",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/FoundationAgents/OpenManus",
    packages=find_namespace_packages(include=["cli_anything.*"]),
    install_requires=[
        "click>=8.0",
        "prompt_toolkit>=3.0",
    ],
    extras_require={
        "test": [
            "pytest>=7.0",
        ],
    },
    package_data={
        "cli_anything.openmanus": ["skills/*.md"],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.11",
    entry_points={
        "console_scripts": [
            "cli-anything-openmanus=cli_anything.openmanus.openmanus_cli:cli",
        ],
    },
)
