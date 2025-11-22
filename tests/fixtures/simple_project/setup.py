from setuptools import setup, find_packages

setup(
    name="simple-project",
    version="1.0.0",
    description="A simple test project",
    packages=find_packages(),
    install_requires=[
        "requests>=2.28.0",
        "numpy>=1.24.0",
    ],
)
