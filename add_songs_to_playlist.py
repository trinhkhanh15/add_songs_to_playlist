#!/usr/bin/env python3
"""
Script tự động thêm bài hát vào Spotify playlist sử dụng thư viện spotipy.

Yêu cầu:
- Spotify Developer Account với Client ID và Client Secret
- File .env chứa thông tin xác thực
- File songs.txt chứa danh sách bài hát cần thêm
"""

import os
import sys
import time
from typing import List, Tuple, Optional
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# Load biến môi trường từ file .env
load_dotenv()


class SpotifyPlaylistManager:
    """Quản lý việc thêm bài hát vào Spotify playlist."""
    
    def __init__(self):
        """Khởi tạo Spotify client với OAuth authentication."""
        # Lấy thông tin xác thực từ biến môi trường
        client_id = os.getenv('SPOTIPY_CLIENT_ID')
        client_secret = os.getenv('SPOTIPY_CLIENT_SECRET')
        redirect_uri = os.getenv('SPOTIPY_REDIRECT_URI', 'http://localhost:8888/callback')
        
        # Kiểm tra thông tin xác thực
        if not client_id or not client_secret:
            raise ValueError(
                "Thiếu SPOTIPY_CLIENT_ID hoặc SPOTIPY_CLIENT_SECRET trong file .env. "
                "Vui lòng kiểm tra lại cấu hình."
            )
        
        # Các scope cần thiết để chỉnh sửa playlist
        scope = "playlist-modify-public playlist-modify-private"
        
        # Tạo Spotify OAuth object
        self.auth_manager = SpotifyOAuth(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scope=scope,
            cache_path=".spotify_cache"
        )
        
        # Tạo Spotify client
        self.sp = spotipy.Spotify(auth_manager=self.auth_manager)
        
        # Lấy thông tin user hiện tại
        try:
            self.user_id = self.sp.current_user()['id']
            print(f"✓ Đã đăng nhập thành công với user: {self.user_id}")
        except Exception as e:
            raise Exception(f"Lỗi xác thực: {e}")
    
    def read_songs_from_file(self, file_path: str = "songs.txt") -> List[str]:
        """
        Đọc danh sách bài hát từ file text.
        
        Args:
            file_path: Đường dẫn đến file chứa danh sách bài hát
            
        Returns:
            List các dòng trong file (mỗi dòng là một bài hát)
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Không tìm thấy file {file_path}")
        
        songs = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Bỏ qua dòng trống và dòng comment (bắt đầu bằng #)
                if line and not line.startswith('#'):
                    songs.append(line)
        
        return songs
    
    def search_track(self, query: str) -> Optional[str]:
        """
        Tìm kiếm bài hát trên Spotify.
        
        Args:
            query: Tên bài hát (có thể kèm tên nghệ sĩ)
            
        Returns:
            track_id của bài hát đầu tiên tìm thấy, None nếu không tìm thấy
        """
        try:
            results = self.sp.search(q=query, type='track', limit=1)
            
            if results['tracks']['items']:
                track = results['tracks']['items'][0]
                track_id = track['id']
                track_name = track['name']
                artists = ', '.join([artist['name'] for artist in track['artists']])
                print(f"  ✓ Tìm thấy: '{track_name}' - {artists} (ID: {track_id})")
                return track_id
            else:
                print(f"  ✗ Không tìm thấy: '{query}'")
                return None
                
        except spotipy.exceptions.SpotifyException as e:
            if e.http_status == 429:  # Rate limit
                retry_after = int(e.headers.get('Retry-After', 60))
                print(f"  ⚠ Rate limit! Đợi {retry_after} giây...")
                time.sleep(retry_after)
                # Thử lại một lần
                return self.search_track(query)
            else:
                print(f"  ✗ Lỗi API khi tìm '{query}': {e}")
                return None
        except Exception as e:
            print(f"  ✗ Lỗi không xác định khi tìm '{query}': {e}")
            return None
    
    def get_playlist_tracks(self, playlist_id: str) -> List[str]:
        """
        Lấy danh sách tất cả track_id trong playlist.
        
        Args:
            playlist_id: ID của playlist
            
        Returns:
            List các track_id trong playlist
        """
        track_ids = []
        results = self.sp.playlist_tracks(playlist_id)
        
        while results:
            for item in results['items']:
                if item['track'] and item['track']['id']:
                    track_ids.append(item['track']['id'])
            
            # Kiểm tra xem còn trang tiếp theo không
            if results['next']:
                results = self.sp.next(results)
            else:
                break
        
        return track_ids
    
    def add_tracks_to_playlist(
        self, 
        playlist_id: str, 
        track_ids: List[str],
        check_duplicates: bool = True
    ) -> Tuple[int, int]:
        """
        Thêm các bài hát vào playlist.
        
        Args:
            playlist_id: ID của playlist
            track_ids: List các track_id cần thêm
            check_duplicates: Có kiểm tra trùng lặp không
            
        Returns:
            Tuple (số bài đã thêm, số bài bị bỏ qua do trùng)
        """
        if not track_ids:
            return 0, 0
        
        # Lấy danh sách bài hát hiện có trong playlist nếu cần kiểm tra trùng
        existing_tracks = set()
        if check_duplicates:
            print("Đang kiểm tra bài hát trùng lặp...")
            existing_tracks = set(self.get_playlist_tracks(playlist_id))
            print(f"  Playlist hiện có {len(existing_tracks)} bài hát")
        
        # Lọc bỏ các bài hát đã có trong playlist
        new_tracks = [tid for tid in track_ids if tid not in existing_tracks]
        skipped = len(track_ids) - len(new_tracks)
        
        if not new_tracks:
            print("Tất cả bài hát đã có trong playlist!")
            return 0, skipped
        
        # Thêm bài hát vào playlist (Spotify API cho phép tối đa 100 bài mỗi lần)
        added = 0
        batch_size = 100
        
        for i in range(0, len(new_tracks), batch_size):
            batch = new_tracks[i:i + batch_size]
            
            try:
                self.sp.playlist_add_items(playlist_id, batch)
                added += len(batch)
                print(f"  ✓ Đã thêm {len(batch)} bài hát vào playlist")
                
                # Đợi một chút để tránh rate limit
                time.sleep(0.5)
                
            except spotipy.exceptions.SpotifyException as e:
                if e.http_status == 429:  # Rate limit
                    retry_after = int(e.headers.get('Retry-After', 60))
                    print(f"  ⚠ Rate limit! Đợi {retry_after} giây...")
                    time.sleep(retry_after)
                    # Thử lại batch này
                    try:
                        self.sp.playlist_add_items(playlist_id, batch)
                        added += len(batch)
                        print(f"  ✓ Đã thêm {len(batch)} bài hát vào playlist (sau retry)")
                    except Exception as retry_e:
                        print(f"  ✗ Lỗi khi thêm batch: {retry_e}")
                else:
                    print(f"  ✗ Lỗi API khi thêm bài hát: {e}")
            except Exception as e:
                print(f"  ✗ Lỗi không xác định: {e}")
        
        return added, skipped
    
    def process_songs(
        self, 
        playlist_id: str, 
        songs: List[str],
        check_duplicates: bool = True
    ):
        """
        Xử lý danh sách bài hát: tìm kiếm và thêm vào playlist.
        
        Args:
            playlist_id: ID của playlist
            songs: List tên bài hát
            check_duplicates: Có kiểm tra trùng lặp không
        """
        print(f"\n{'='*60}")
        print(f"Bắt đầu xử lý {len(songs)} bài hát...")
        print(f"{'='*60}\n")
        
        # Tìm kiếm các bài hát
        track_ids = []
        not_found = []
        
        for i, song in enumerate(songs, 1):
            print(f"[{i}/{len(songs)}] Đang tìm: '{song}'")
            track_id = self.search_track(song)
            
            if track_id:
                track_ids.append(track_id)
            else:
                not_found.append(song)
            
            # Đợi một chút để tránh rate limit
            time.sleep(0.2)
        
        print(f"\n{'='*60}")
        print(f"Kết quả tìm kiếm:")
        print(f"  - Tìm thấy: {len(track_ids)} bài")
        print(f"  - Không tìm thấy: {len(not_found)} bài")
        
        if not_found:
            print(f"\nCác bài hát không tìm thấy:")
            for song in not_found:
                print(f"  - {song}")
        
        # Thêm bài hát vào playlist
        if track_ids:
            print(f"\n{'='*60}")
            print(f"Đang thêm bài hát vào playlist...")
            print(f"{'='*60}\n")
            
            added, skipped = self.add_tracks_to_playlist(
                playlist_id, 
                track_ids, 
                check_duplicates
            )
            
            print(f"\n{'='*60}")
            print(f"Hoàn thành!")
            print(f"  - Đã thêm: {added} bài hát mới")
            print(f"  - Bỏ qua (trùng): {skipped} bài hát")
            print(f"  - Không tìm thấy: {len(not_found)} bài hát")
            print(f"{'='*60}\n")
        else:
            print("\nKhông có bài hát nào để thêm vào playlist.")


def main():
    """Hàm main để chạy script."""
    try:
        # Khởi tạo Spotify Playlist Manager
        manager = SpotifyPlaylistManager()
        
        # Lấy Playlist ID từ biến môi trường hoặc file config
        playlist_id = os.getenv('SPOTIFY_PLAYLIST_ID')
        
        if not playlist_id:
            # Nếu không có trong .env, hỏi người dùng
            playlist_id = input("Nhập Spotify Playlist ID: ").strip()
            if not playlist_id:
                print("Lỗi: Cần có Playlist ID!")
                sys.exit(1)
        
        # Đọc danh sách bài hát
        songs_file = os.getenv('SONGS_FILE', 'songs.txt')
        
        try:
            songs = manager.read_songs_from_file(songs_file)
            print(f"Đã đọc {len(songs)} bài hát từ file {songs_file}")
        except FileNotFoundError:
            print(f"Không tìm thấy file {songs_file}")
            print("Bạn có muốn nhập danh sách bài hát từ console không? (y/n): ", end='')
            choice = input().strip().lower()
            
            if choice == 'y':
                print("Nhập danh sách bài hát (mỗi dòng một bài, nhấn Enter 2 lần để kết thúc):")
                songs = []
                while True:
                    line = input()
                    if not line:
                        break
                    songs.append(line.strip())
            else:
                print("Tạo file songs.txt và thử lại!")
                sys.exit(1)
        
        if not songs:
            print("Danh sách bài hát trống!")
            sys.exit(1)
        
        # Xử lý và thêm bài hát vào playlist
        check_duplicates = os.getenv('CHECK_DUPLICATES', 'true').lower() == 'true'
        manager.process_songs(playlist_id, songs, check_duplicates)
        
    except KeyboardInterrupt:
        print("\n\nĐã hủy bởi người dùng.")
        sys.exit(0)
    except Exception as e:
        print(f"\nLỗi: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
