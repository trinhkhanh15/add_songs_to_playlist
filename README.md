# Spotify Playlist Manager - Tự động thêm bài hát vào Playlist

Script Python tự động thêm bài hát vào Spotify playlist sử dụng thư viện `spotipy`.

## Tính năng

- ✅ Tự động tìm kiếm bài hát trên Spotify
- ✅ Thêm bài hát vào playlist với OAuth authentication
- ✅ Kiểm tra và tránh trùng lặp bài hát
- ✅ Xử lý rate limit và lỗi API
- ✅ Đọc danh sách bài hát từ file hoặc nhập trực tiếp
- ✅ Hỗ trợ cả playlist public và private

## Yêu cầu

- Python 3.7 trở lên
- Tài khoản Spotify (miễn phí hoặc Premium)
- Spotify Developer Account để lấy Client ID và Client Secret

## Cài đặt

### 1. Clone repository và cài đặt dependencies

```bash
# Cài đặt các thư viện cần thiết
pip install -r requirements.txt
```

### 2. Tạo Spotify App và lấy Credentials

1. Truy cập [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Đăng nhập bằng tài khoản Spotify của bạn
3. Click **"Create App"**
4. Điền thông tin:
   - **App name**: Tên bất kỳ (ví dụ: "My Playlist Manager")
   - **App description**: Mô tả ngắn
   - **Redirect URI**: `http://localhost:8888/callback`
   - Chọn **"Web API"**
   - Chấp nhận điều khoản và click **"Save"**
5. Trong trang App, bạn sẽ thấy:
   - **Client ID**: Copy giá trị này
   - **Client Secret**: Click "Show" và copy giá trị này

### 3. Cấu hình file .env

Tạo file `.env` trong thư mục gốc của project với nội dung sau:

```env
# Spotify API Credentials
SPOTIPY_CLIENT_ID=your_client_id_here
SPOTIPY_CLIENT_SECRET=your_client_secret_here

# Redirect URI
SPOTIPY_REDIRECT_URI=http://localhost:8888/callback

# Spotify Playlist ID (tùy chọn - có thể nhập khi chạy script)
SPOTIFY_PLAYLIST_ID=your_playlist_id_here

# File chứa danh sách bài hát
SONGS_FILE=songs.txt

# Có kiểm tra trùng lặp không (true/false)
CHECK_DUPLICATES=true
```

**Lưu ý quan trọng về bảo mật:**
- ⚠️ **KHÔNG BAO GIỜ** commit file `.env` lên Git (đã có trong `.gitignore`)
- ⚠️ **KHÔNG CHIA SẺ** Client Secret với ai
- ⚠️ Nếu Client Secret bị lộ, hãy tạo lại trong Spotify Dashboard

### 4. Lấy Playlist ID

Có 2 cách để lấy Playlist ID:

**Cách 1: Từ URL Spotify Web**
1. Mở playlist trên [Spotify Web Player](https://open.spotify.com)
2. Copy URL, ví dụ: `https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M`
3. ID là phần sau `/playlist/`: `37i9dQZF1DXcBWIGoYBM5M`

**Cách 2: Từ Spotify Desktop App**
1. Right-click vào playlist → **Share** → **Copy link to playlist**
2. ID là phần sau `/playlist/` trong link

### 5. Chuẩn bị danh sách bài hát

Tạo file `songs.txt` với danh sách bài hát, mỗi dòng một bài:

```
Bohemian Rhapsody - Queen
Imagine - John Lennon
Hotel California - Eagles
Stairway to Heaven - Led Zeppelin
Billie Jean - Michael Jackson
```

**Format:**
- Mỗi dòng một bài hát
- Có thể chỉ ghi tên bài: `Bohemian Rhapsody`
- Hoặc kèm nghệ sĩ: `Bohemian Rhapsody - Queen` (khuyến nghị để tìm chính xác hơn)
- Dòng bắt đầu bằng `#` sẽ bị bỏ qua (comment)
- Dòng trống sẽ bị bỏ qua

## Sử dụng

### Chạy script

```bash
python add_songs_to_playlist.py
```

### Quy trình xác thực

Lần đầu tiên chạy script:
1. Script sẽ mở trình duyệt tự động
2. Đăng nhập vào Spotify nếu chưa đăng nhập
3. Xác nhận quyền truy cập cho app
4. Token sẽ được lưu trong file `.spotify_cache` để dùng cho các lần sau

### Các trường hợp sử dụng

**1. Sử dụng Playlist ID từ file .env:**
```bash
# Đã cấu hình SPOTIFY_PLAYLIST_ID trong .env
python add_songs_to_playlist.py
```

**2. Nhập Playlist ID khi chạy:**
```bash
# Không có SPOTIFY_PLAYLIST_ID trong .env
python add_songs_to_playlist.py
# Script sẽ hỏi bạn nhập Playlist ID
```

**3. Sử dụng file bài hát khác:**
```bash
# Thay đổi SONGS_FILE trong .env hoặc
export SONGS_FILE=my_songs.txt
python add_songs_to_playlist.py
```

**4. Nhập bài hát trực tiếp từ console:**
```bash
# Nếu không tìm thấy songs.txt, script sẽ hỏi có muốn nhập từ console không
python add_songs_to_playlist.py
```

## Xử lý lỗi

### Rate Limit
Script tự động xử lý rate limit của Spotify API:
- Khi gặp rate limit, script sẽ đợi theo thời gian được chỉ định
- Tự động retry sau khi đợi

### Bài hát không tìm thấy
- Script sẽ hiển thị danh sách các bài hát không tìm thấy
- Kiểm tra lại tên bài hát và nghệ sĩ trong file `songs.txt`
- Thử format: `Tên bài hát - Tên nghệ sĩ` để tìm chính xác hơn

### Lỗi xác thực
- Kiểm tra lại `SPOTIPY_CLIENT_ID` và `SPOTIPY_CLIENT_SECRET` trong file `.env`
- Xóa file `.spotify_cache` và thử lại
- Đảm bảo Redirect URI trong Dashboard khớp với `.env`

## Cấu trúc project

```
automatic_download_music/
├── add_songs_to_playlist.py  # Script chính
├── requirements.txt           # Dependencies
├── songs.txt                  # Danh sách bài hát mẫu
├── .env                       # File cấu hình (tạo mới)
├── .env.example              # Mẫu file .env
├── .spotify_cache            # Token cache (tự động tạo)
├── .gitignore                # Git ignore rules
└── README.md                 # File này
```

## Troubleshooting

### Lỗi: "ModuleNotFoundError: No module named 'spotipy'"
```bash
pip install -r requirements.txt
```

### Lỗi: "Invalid client" hoặc "Invalid client secret"
- Kiểm tra lại Client ID và Client Secret trong file `.env`
- Đảm bảo không có khoảng trắng thừa
- Tạo lại credentials trong Spotify Dashboard nếu cần

### Lỗi: "Redirect URI mismatch"
- Đảm bảo Redirect URI trong Spotify Dashboard là: `http://localhost:8888/callback`
- Đảm bảo `SPOTIPY_REDIRECT_URI` trong `.env` khớp với Dashboard

### Script không tìm thấy bài hát
- Thử format: `Tên bài hát - Tên nghệ sĩ`
- Kiểm tra chính tả
- Một số bài hát có thể không có trên Spotify

## Bảo mật

- ✅ File `.env` đã được thêm vào `.gitignore`
- ✅ Token được lưu local trong `.spotify_cache`
- ⚠️ **KHÔNG BAO GIỜ** chia sẻ file `.env` hoặc `.spotify_cache`
- ⚠️ Nếu Client Secret bị lộ, tạo lại ngay trong Spotify Dashboard

## License

MIT License - Tự do sử dụng và chỉnh sửa.

## Đóng góp

Mọi đóng góp đều được chào đón! Vui lòng tạo issue hoặc pull request.
