"""
09 - Batch Process Videos
Script untuk memproses multiple video sekaligus
Berguna untuk processing rekaman CCTV atau arsip video
"""

import os
import glob
from pathlib import Path
from face_detector_yolo import YOLOFaceDetector
from face_recognizer_arcface import ArcFaceRecognizer
from attendance_manager import AttendanceManager
from unknown_face_collector import UnknownFaceCollector
import cv2
import time

class BatchVideoProcessor:
    """Class untuk batch processing multiple videos"""
    
    def __init__(self):
        print("=== Batch Video Processor - GKI Karawaci ===\n")
        
        # Import main system
        from importlib import import_module
        video_module = import_module('07_main_system_video')
        self.SystemClass = video_module.AttendanceSystemVideo
    
    def process_directory(self, input_dir, output_dir=None, video_extensions=['*.mp4', '*.avi', '*.mov', '*.mkv']):
        """
        Proses semua video dalam direktori
        
        Args:
            input_dir: Direktori berisi video
            output_dir: Direktori untuk output (opsional)
            video_extensions: List ekstensi video yang akan diproses
        """
        # Cari semua video
        video_files = []
        for ext in video_extensions:
            video_files.extend(glob.glob(os.path.join(input_dir, ext)))
        
        if len(video_files) == 0:
            print(f"⚠ Tidak ada video ditemukan di: {input_dir}")
            return
        
        print(f"Ditemukan {len(video_files)} video:\n")
        for idx, video in enumerate(video_files, 1):
            print(f"  {idx}. {os.path.basename(video)}")
        
        print(f"\nTotal video: {len(video_files)}")
        proceed = input("Lanjutkan processing? (y/n): ").strip().lower()
        
        if proceed != 'y':
            print("Dibatalkan")
            return
        
        # Setup output directory
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            print(f"\nOutput akan disimpan ke: {output_dir}")
        
        # Inisialisasi sistem
        system = self.SystemClass()
        
        # Process setiap video
        total_start = time.time()
        
        for idx, video_path in enumerate(video_files, 1):
            print(f"\n{'='*60}")
            print(f"Processing [{idx}/{len(video_files)}]: {os.path.basename(video_path)}")
            print('='*60)
            
            # Tentukan output path
            output_path = None
            if output_dir:
                basename = os.path.basename(video_path)
                name, ext = os.path.splitext(basename)
                output_path = os.path.join(output_dir, f"{name}_processed{ext}")
            
            # Process video
            try:
                start = time.time()
                system.process_video(
                    video_path=video_path,
                    output_path=output_path,
                    show_video=False  # Headless mode untuk batch
                )
                elapsed = time.time() - start
                print(f"✓ Selesai dalam {elapsed:.2f} detik")
            except Exception as e:
                print(f"⚠ Error processing {video_path}: {e}")
                continue
        
        total_elapsed = time.time() - total_start
        print(f"\n{'='*60}")
        print(f"BATCH PROCESSING SELESAI")
        print(f"Total waktu: {total_elapsed:.2f} detik ({total_elapsed/60:.2f} menit)")
        print(f"Video diproses: {len(video_files)}")
        print('='*60)
    
    def process_file_list(self, file_list_path, output_dir=None):
        """
        Proses video dari daftar file
        
        Args:
            file_list_path: Path ke file txt berisi daftar video (satu per baris)
            output_dir: Direktori untuk output (opsional)
        """
        with open(file_list_path, 'r') as f:
            video_files = [line.strip() for line in f if line.strip()]
        
        # Filter file yang tidak ada
        existing_files = []
        for video_path in video_files:
            if os.path.exists(video_path):
                existing_files.append(video_path)
            else:
                print(f"⚠ File tidak ditemukan (skip): {video_path}")
        
        if len(existing_files) == 0:
            print("⚠ Tidak ada video valid")
            return
        
        print(f"Ditemukan {len(existing_files)} video valid dari {len(video_files)}\n")
        
        # Setup output
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        
        # Process
        system = self.SystemClass()
        
        for idx, video_path in enumerate(existing_files, 1):
            print(f"\n{'='*60}")
            print(f"Processing [{idx}/{len(existing_files)}]: {os.path.basename(video_path)}")
            print('='*60)
            
            output_path = None
            if output_dir:
                basename = os.path.basename(video_path)
                name, ext = os.path.splitext(basename)
                output_path = os.path.join(output_dir, f"{name}_processed{ext}")
            
            try:
                system.process_video(
                    video_path=video_path,
                    output_path=output_path,
                    show_video=False
                )
            except Exception as e:
                print(f"⚠ Error: {e}")
                continue

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Batch Process Videos - GKI Karawaci')
    parser.add_argument('-d', '--directory', type=str,
                       help='Direktori berisi video untuk diproses')
    parser.add_argument('-f', '--file-list', type=str,
                       help='File txt berisi daftar path video (satu per baris)')
    parser.add_argument('-o', '--output', type=str,
                       help='Direktori untuk menyimpan output video')
    
    args = parser.parse_args()
    
    if not args.directory and not args.file_list:
        print("Error: Harus menyediakan --directory atau --file-list")
        print("\nContoh penggunaan:")
        print("  python 09_batch_process_videos.py -d /path/to/videos -o /path/to/output")
        print("  python 09_batch_process_videos.py -f video_list.txt -o /path/to/output")
        return
    
    processor = BatchVideoProcessor()
    
    if args.directory:
        processor.process_directory(args.directory, args.output)
    elif args.file_list:
        processor.process_file_list(args.file_list, args.output)

if __name__ == "__main__":
    main()
