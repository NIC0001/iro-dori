# iro-dori

**iro-dori** is a Streamlit-based web application for labeling colors in images. This tool runs in a Docker environment and allows users to extract color codes by clicking on images, supporting multi-step labeling based on custom column definitions.

## Features
- Directory Selection: Select image directories dynamically from the sidebar.
- Interactive Labeling: Click on images to extract and save hex color codes.
- Zoom Cursor: Automatically changes the cursor to a magnifying glass for precise clicking.
- Multi-step Workflow: Define multiple columns (e.g., base_color, shadow_color) to label sequentially for a single image.
- CSV Export: Automatically saves results to a CSV file.
- Responsive: Images are automatically resized to fit the screen while maintaining coordinate accuracy.

## Prerequisites
- Docker
- Docker Compose

## Directory Structure
The project expects the following directory structure:
```
.
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── src/
│   └── app.py
├── images/           # Place your image folders here (e.g., images/dataset1/)
└── etc/
    └── columns       # Configuration file for label columns
```

## Setup & Usage
1. Prepare Configuration

    Create a `columns` file in the `etc/` directory to define the fields you want to label.

    **Example** etc/columns:
    ```
    base_color
    highlight_color
    shadow_color
    ```

2. Prepare Images

    Create subdirectories inside an `images/` directory (or map your own directory in `docker-compose.yml`) and place your images there.
    ```
    mkdir -p images/dataset1
    # Copy your images to images/dataset1/
    ```

3. Run with Docker Compose

    Build and start the container:
    ```
    docker-compose up --build
    ```

4. Access the App

    Open your browser and navigate to: http://localhost:8501

5. Labeling

    1. Select the image directory from the sidebar.
    2. Click on the image to select a color for the current step.
    3. Click Confirm to save the temporary selection or Skip to leave it empty.
    4. Once all columns for an image are processed, the data is saved to csv/color_labels.csv, and the app moves to the next image.

## Output

The labeling results are saved in the csv/ directory relative to your mapped volume.

**Example** csv/color_labels.csv:
```
filename,base_color,highlight_color,shadow_color
image01.jpg,#ff0000,#ffcccc,#990000
image02.png,#00ff00,,#009900
```

## License
The source code is licensed MIT. The website content is licensed CC BY 4.0.
