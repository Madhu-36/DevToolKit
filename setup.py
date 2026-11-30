from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="devtoolkit",
    version="1.0.0",
    description="A collection of handy developer utilities — right from your terminal.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Madhu-36",
    url="https://github.com/Madhu-36/DevToolKit",
    py_modules=["devtoolkit"],
    packages=find_packages(),
    python_requires=">=3.7",
    entry_points={
        "console_scripts": [
            "devtoolkit=devtoolkit:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Utilities",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
)
