FROM nvidia/cuda:12.8.0-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive TZ=US/Pacific
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# ── System packages ──────────────────────────────────────────────────────────
RUN apt-get update --fix-missing && apt-get install -y \
    wget bzip2 ca-certificates curl git vim tmux \
    g++ gcc g++-12 gcc-12 build-essential cmake checkinstall gfortran \
    libjpeg-dev libtiff-dev pkg-config yasm \
    libavcodec-dev libavformat-dev libswscale-dev libdc1394-dev \
    libxine2-dev libv4l-dev \
    libgtk2.0-dev libtbb-dev libatlas-base-dev \
    libprotobuf-dev protobuf-compiler \
    libgoogle-glog-dev libgflags-dev \
    libgphoto2-dev libhdf5-dev doxygen \
    libflann-dev libboost-all-dev \
    libyaml-cpp-dev cmake-curses-gui libzmq3-dev \
    freeglut3-dev libgl1-mesa-dev libglu1-mesa-dev \
    libglfw3-dev libosmesa6-dev \
    libgles2-mesa-dev libegl1-mesa-dev \
    && rm -rf /var/lib/apt/lists/*

# ── Miniforge (conda-forge only, no Anaconda TOS) ────────────────────────────
SHELL ["/bin/bash", "--login", "-c"]
RUN wget --quiet https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh -O /miniforge.sh && \
    bash /miniforge.sh -b -p /opt/conda && \
    rm /miniforge.sh && \
    /opt/conda/bin/conda init bash
ENV PATH=/opt/conda/bin:$PATH

# ── Conda environment (Python 3.11 + build tools) ────────────────────────────
COPY environment.yml /tmp/environment.yml
RUN conda env create -f /tmp/environment.yml && conda clean -afy
ENV CONDA_DEFAULT_ENV=foundationpose
ENV PATH=/opt/conda/envs/foundationpose/bin:$PATH

# ── CUDA environment ──────────────────────────────────────────────────────────
ENV CUDA_HOME=/usr/local/cuda
ENV PATH=$CUDA_HOME/bin:$PATH
ENV LD_LIBRARY_PATH=/opt/conda/envs/foundationpose/lib:$CUDA_HOME/lib64:$LD_LIBRARY_PATH
# conda's cxx-compiler can install GCC 14 which CUDA 12.8 rejects (max < 14)
# Pin to system GCC 12 for all CUDA extension builds
ENV CC=/usr/bin/gcc-12
ENV CXX=/usr/bin/g++-12
# No GPU during docker build — explicitly target Blackwell (10.0) + recent archs
ENV TORCH_CUDA_ARCH_LIST="8.6;8.9;9.0;10.0+PTX"

# ── PyTorch 2.8.0 + CUDA 12.8 ────────────────────────────────────────────────
RUN pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128

# ── nvdiffrast (build from source against PyTorch 2.8) ───────────────────────
RUN pip install --no-build-isolation git+https://github.com/NVlabs/nvdiffrast.git

# ── kaolin (latest release: Blackwell + PyTorch 2.8 + CUDA 12.9 ready) ────────
RUN pip install kaolin

# ── Python requirements (kornia, open3d, warp-lang ≥1.5, etc.) ───────────────
COPY requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt && \
    pip install "warp-lang>=1.5"

# ── Runtime config ────────────────────────────────────────────────────────────
ENV OPENCV_IO_ENABLE_OPENEXR=1
ENV SHELL=/bin/bash
RUN ln -sf /bin/bash /bin/sh
RUN echo "conda activate foundationpose" >> ~/.bashrc

WORKDIR /workspace/FoundationPose
