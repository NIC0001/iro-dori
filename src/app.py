import streamlit as st
import pandas as pd
from PIL import Image
import os
import glob
from streamlit_image_coordinates import streamlit_image_coordinates

class IroDori:
    def __init__(self):
        # Path constants aligned with Docker Compose settings
        self.DATA_ROOT_DIR = "/app/data"
        self.ETC_DIR = "/app/etc"
        self.CSV_DIR = "/app/csv"

    def get_subdirectories(self, directory):
        """Get a list of immediate subdirectories in the specified directory"""
        if not os.path.exists(directory):
            return []
        subs = [d for d in os.listdir(directory) if os.path.isdir(os.path.join(directory, d))]
        return sorted(subs)

    def get_image_files(self, directory):
        """Get and sort the list of image files in the specified directory"""
        extensions = ['*.jpg', '*.jpeg', '*.png', '*.bmp', '*.webp']
        files = []
        if not os.path.exists(directory):
            return []
            
        for ext in extensions:
            files.extend(glob.glob(os.path.join(directory, ext)))
            files.extend(glob.glob(os.path.join(directory, ext.upper())))
        return sorted(list(set(files)))

    def get_target_columns(self):
        """
        Read the /app/etc/columns file and return a list.
        Returns a default column list if the file does not exist.
        """
        columns_file = os.path.join(self.ETC_DIR, "columns")
        if os.path.exists(columns_file):
            try:
                with open(columns_file, "r", encoding="utf-8") as f:
                    lines = [line.strip() for line in f.readlines() if line.strip()]
                if lines:
                    return lines
            except Exception as e:
                st.error(f"Failed to read columns file: {e}")
        
        return ["color"]

    def rgb_to_hex(self, rgb):
        """Convert RGB tuple to hex color code"""
        return '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2])

    def save_label(self, csv_path, image_path, collected_data):
        """
        Save/Update label to CSV (Overwrite if the same filename exists)
        collected_data: { "col1": "#..." }
        """
        filename = os.path.basename(image_path)
        
        row_data = {
            "filename": filename,
        }
        row_data.update(collected_data)

        if os.path.exists(csv_path):
            try:
                df = pd.read_csv(csv_path)
                # Check if there is a row with a matching filename
                if 'filename' in df.columns:
                    mask = df['filename'] == filename
                else:
                    mask = pd.Series([False] * len(df))
                
                if mask.any():
                    # Update existing row
                    for key, value in row_data.items():
                        df.loc[mask, key] = value
                else:
                    # Add new row
                    df_new = pd.DataFrame([row_data])
                    df = pd.concat([df, df_new], ignore_index=True)
                
                df.to_csv(csv_path, index=False)
            except Exception as e:
                st.error(f"CSV save error: {e}")
        else:
            # Create new file
            df = pd.DataFrame([row_data])
            df.to_csv(csv_path, index=False)

    def initialize_session_state(self):
        """Initialize Session State"""
        if 'current_index' not in st.session_state:
            st.session_state.current_index = 0
        
        # State for multi-column input
        if 'current_col_idx' not in st.session_state:
            st.session_state.current_col_idx = 0
        if 'temp_data' not in st.session_state:
            st.session_state.temp_data = {}
        if 'last_click_coords' not in st.session_state:
            st.session_state.last_click_coords = None
        if 'last_click_color' not in st.session_state:
            st.session_state.last_click_color = None

    def proceed_next(self, target_columns, csv_path, current_file, image_files):
        """Process to proceed to the next step or next image"""
        # Move to next column
        st.session_state.current_col_idx += 1
        
        # Reset
        st.session_state.last_click_color = None
        st.session_state.last_click_coords = None
        
        # Check if all columns are completed
        if st.session_state.current_col_idx >= len(target_columns):
            # Save CSV
            self.save_label(csv_path, current_file, st.session_state.temp_data)
            st.success("All columns completed. Saved.")
            
            # Move to next image
            if st.session_state.current_index < len(image_files) - 1:
                st.session_state.current_index += 1
            else:
                st.info("All images have been processed!")
            
            # Complete reset of input state
            st.session_state.current_col_idx = 0
            st.session_state.temp_data = {}

    def run(self):
        """Main application execution process"""
        st.set_page_config(page_title="iro-dori", layout="wide")
        st.title("🎨 iro-dori: Image Color Picker Tool")

        self.initialize_session_state()

        # --- Sidebar: Settings Area ---
        st.sidebar.header("Settings")
        
        # Get subdirectories
        subdirs = self.get_subdirectories(self.DATA_ROOT_DIR)
        
        # Build options: root (.) + subdirectories
        dir_options = ["."] + subdirs
        
        # Display format: ./name/
        def format_dir_option(option):
            if option == ".":
                return "./ (root)"
            return f"./{option}/"

        selected_subdir = st.sidebar.selectbox(
            "Select Image Directory", 
            dir_options,
            format_func=format_dir_option
        )
        
        # Join paths
        if selected_subdir == ".":
            target_dir = self.DATA_ROOT_DIR
        else:
            target_dir = os.path.join(self.DATA_ROOT_DIR, selected_subdir)
        
        # Detect directory change
        if 'last_dir' not in st.session_state:
            st.session_state.last_dir = target_dir
        
        # Reset process
        if st.sidebar.button("search") or st.session_state.last_dir != target_dir:
            st.session_state.current_index = 0
            st.session_state.last_dir = target_dir
            st.session_state.current_col_idx = 0
            st.session_state.temp_data = {}
            st.session_state.last_click_coords = None
            st.session_state.last_click_color = None
            st.rerun()

        if not os.path.exists(target_dir):
            st.error(f"Directory not found: {target_dir}")
            return

        # CSV path settings
        if not os.path.exists(self.CSV_DIR):
            try:
                os.makedirs(self.CSV_DIR)
            except OSError:
                pass
        csv_path = os.path.join(self.CSV_DIR, "color_labels.csv")

        # Get image list
        image_files = self.get_image_files(target_dir)
        if not image_files:
            st.warning(f"No images found in the specified directory: {target_dir}")
            # Do not return so that settings can still be changed even if no images
        
        # Get column definitions
        target_columns = self.get_target_columns()
        if not target_columns:
            st.error("Column definitions not found.")
            return

        # --- Sidebar: Information Display ---
        st.sidebar.markdown("---")
        st.sidebar.text(f"Images: {len(image_files)}")
        st.sidebar.text(f"Columns: {len(target_columns)}")
        with st.sidebar.expander("Column List"):
            st.write(target_columns)
        
        if not image_files:
            return

        # Select image index
        new_index = st.sidebar.number_input(
            "Image Index", 
            min_value=0, 
            max_value=len(image_files)-1, 
            value=st.session_state.current_index
        )
        if new_index != st.session_state.current_index:
            st.session_state.current_index = new_index
            st.session_state.current_col_idx = 0
            st.session_state.temp_data = {}
            st.session_state.last_click_coords = None
            st.session_state.last_click_color = None
            st.rerun()

        # --- Main Area ---
        current_file = image_files[st.session_state.current_index]
        current_col_name = target_columns[st.session_state.current_col_idx]
        
        st.subheader(f"Working on: {os.path.basename(current_file)}")

        col1, col2 = st.columns([2, 1])

        with col1:
            try:
                img = Image.open(current_file)
                original_w, original_h = img.size
                
                # Resize image
                MAX_WIDTH = 700
                ratio = 1.0
                display_img = img
                if original_w > MAX_WIDTH:
                    ratio = MAX_WIDTH / original_w
                    new_h = int(original_h * ratio)
                    display_img = img.resize((MAX_WIDTH, new_h))
                
                # Display image & detect click
                coords_key = f"coords_{current_file}_{st.session_state.current_col_idx}"
                value = streamlit_image_coordinates(display_img, key=coords_key)
                
                if value is not None:
                    dx, dy = value['x'], value['y']
                    ox = int(dx / ratio)
                    oy = int(dy / ratio)
                    ox = min(max(0, ox), original_w - 1)
                    oy = min(max(0, oy), original_h - 1)
                    
                    pixel = img.getpixel((ox, oy))
                    if len(pixel) >= 3:
                        hex_c = self.rgb_to_hex(pixel[:3])
                        st.session_state.last_click_color = hex_c
                        st.session_state.last_click_coords = (ox, oy)

            except Exception as e:
                st.error(f"Image Error: {e}")

        with col2:
            st.write("### Operations")
            
            progress_text = f"Step {st.session_state.current_col_idx + 1}/{len(target_columns)}: Please select color for **'{current_col_name}'**"
            st.info(progress_text)
            
            if st.session_state.last_click_color:
                st.color_picker("Selected Color", st.session_state.last_click_color, disabled=True)
                st.write(f"Code: `{st.session_state.last_click_color}`")
                st.write(f"Pos: {st.session_state.last_click_coords}")
            else:
                st.write("Click the image to select a color.")

            st.write("")
            st.write("")
            
            b_col1, b_col2 = st.columns(2)
            
            can_submit = st.session_state.last_click_color is not None
            if b_col1.button("Confirm", type="primary", disabled=not can_submit):
                c_name = target_columns[st.session_state.current_col_idx]
                st.session_state.temp_data[c_name] = st.session_state.last_click_color
                self.proceed_next(target_columns, csv_path, current_file, image_files)
                st.rerun()

            if b_col2.button("Skip"):
                c_name = target_columns[st.session_state.current_col_idx]
                st.session_state.temp_data[c_name] = None
                self.proceed_next(target_columns, csv_path, current_file, image_files)
                st.rerun()

            st.markdown("---")
            if st.session_state.temp_data:
                with st.expander("Current Input Status"):
                    st.json(st.session_state.temp_data)

        # Display CSV (Always displayed)
        st.markdown("---")
        if os.path.exists(csv_path):
            st.write("### Saved Data (Latest 5)")
            try:
                df = pd.read_csv(csv_path)
                st.dataframe(df.tail(5))
                with open(csv_path, "rb") as f:
                    st.download_button(
                        "Download CSV", f, "color_labels.csv", "text/csv"
                    )
            except Exception:
                pass

if __name__ == "__main__":
    app = IroDori()
    app.run()