# Nâng cấp ứng dụng TKB – tích hợp môn Giáo dục AI

## Những gì đã sửa

1. Nhận diện `GD (AI)`, `GD AI` và `Giáo dục AI` là cùng một môn.
2. Giữ `(AI)` trong tên môn khi đọc Excel; không hiểu nhầm chữ AI trong `GD (AI)` là tên giáo viên.
3. Bổ sung `Giáo dục AI` vào danh sách môn hợp lệ. Đây là lỗi trực tiếp làm 7 tiết AI của giáo viên Đậm bị loại khỏi bộ đếm.
4. Trên lịch cá nhân, tiết AI hiển thị đậm theo mẫu `GD (AI) (Đậm)` (tên giáo viên thay đổi theo giáo viên đang chọn).
5. Thêm phụ lục 2 đã tích hợp 12 tiết AI cho mỗi khối 3, 4, 5.

## Phân bổ 12 tiết AI

Mỗi khối có 12 tiết/năm, chia 6 tiết học kỳ I và 6 tiết học kỳ II:

- Học kỳ I: tuần 1, 4, 7, 10, 13, 16.
- Học kỳ II: tuần 19, 22, 25, 28, 31, 34.

Nội dung từng tiết bám theo kế hoạch môn Giáo dục AI của khối tương ứng trong tệp người dùng cung cấp. Với các bài có thời lượng 2 tiết, phụ lục tách rõ Tiết 1 và Tiết 2.

## Đối chiếu tuần 16

Từ workbook tháng 12/2026:
- Điểm BN: 5 tiết của giáo viên Đậm.
- Điểm TT: 12 tiết.
- Điểm BB: 9 tiết.
- Tổng đúng: 26 tiết.

Trong đó có 7 tiết `GD (AI)` của giáo viên Đậm bị loại do parser cũ xóa phần `(AI)` khi tách tên giáo viên/môn học, khiến môn còn lại chỉ là `GD` và không thuộc danh sách môn hợp lệ. Sau sửa, bộ lọc nhận diện 7 tiết này.

## Các tệp chính

- `app.js`: sửa parser, chuẩn hóa môn AI, bộ lọc môn hợp lệ và nhãn lịch cá nhân.
- `styles.css`: in đậm nhãn môn AI.
- `index.html`: cập nhật cache-busting và nhãn phiên bản.
- `PHU_LUC_2_TICH_HOP_GIAO_DUC_AI_2026_2027.docx`: phụ lục 2 bổ sung AI.
- `DU_LIEU_DOI_CHIEU/TKB_THANG_12_2026_TUAN_16.xlsx`: workbook đối chiếu.
- `TESTS/test_ai_subject.js`: kiểm thử hồi quy môn AI.

## Cách cập nhật trên GitHub bằng VS Code

### 1. Sao lưu

Tải hoặc sao chép thư mục repository hiện tại thành một bản sao dự phòng. Không xóa `.git`.

### 2. Chép các tệp đã sửa

Giải nén gói cập nhật. Chép đè `app.js`, `styles.css`, `index.html` vào thư mục repository hiện tại. Chép thêm:
- `PHU_LUC_2_TICH_HOP_GIAO_DUC_AI_2026_2027.docx`
- `TESTS/test_ai_subject.js`
- `HUONG_DAN_TICH_HOP_AI_GITHUB.md`

Giữ nguyên các tệp cấu hình Supabase và các tệp khác của dự án.

### 3. Chạy kiểm tra

Mở Terminal trong VS Code, tại thư mục repository:

```bash
node --check app.js
node TESTS/test_ai_subject.js
node TESTS/test_calendar_v6.js
```

Kết quả mong đợi:
- `node --check app.js`: không báo lỗi cú pháp.
- Kiểm thử AI: `PASS`.
- Kiểm thử lịch 35 tuần: `ALL PASS`.

### 4. Kiểm tra thay đổi

```bash
git status
git diff -- app.js styles.css index.html
```

Đảm bảo chỉ có các tệp dự kiến thay đổi. Không đưa mật khẩu, access token, khóa bí mật hoặc workbook thời khóa biểu cá nhân có thông tin lớp/giáo viên lên GitHub công khai. Workbook tuần 16 chỉ dùng đối chiếu ở máy cá nhân và đã được thêm vào `.gitignore`.

### 5. Commit

```bash
git add app.js styles.css index.html .gitignore TESTS/test_ai_subject.js PHU_LUC_2_TICH_HOP_GIAO_DUC_AI_2026_2027.docx HUONG_DAN_TICH_HOP_AI_GITHUB.md
git commit -m "Fix AI timetable counting and integrate AI curriculum"
```

### 6. Push lên GitHub

```bash
git push origin main
```

Nếu nhánh hiện tại không phải `main`, kiểm tra bằng `git branch --show-current` và push đúng tên nhánh.

## Sau khi deploy

1. Mở lại ứng dụng và chọn giáo viên `Đậm`.
2. Tải lại ứng dụng. Nếu bản TKB cũ còn trường `source_cell`, ứng dụng tự nhận diện và sửa lại 7 tiết AI; nếu dữ liệu nguồn không còn thì tải lại workbook tháng 12/2026 (tuần 16).
3. Kiểm tra tổng số tiết phải là **26**, không phải 19.
4. Kiểm tra các tiết AI hiển thị đậm dưới tên `GD (AI) (Đậm)`.
5. Tải tệp phụ lục 2 mới lên mục nhập Phụ lục 2 trong ứng dụng để ghép tên bài AI theo tuần.
6. Kiểm tra tuần 16 đã ghép bài `Giáo dục AI` lớp 3, 4, 5. Nếu một lớp không có tiết AI trong TKB tuần đó thì phụ lục không tự tạo thêm tiết ngoài TKB.

## Lưu ý quan trọng

Bản cập nhật không tự ghi dữ liệu lên Supabase và không tự push GitHub. Giáo viên cần tải lại workbook tuần 16 và nhập phụ lục AI mới trong giao diện ứng dụng. Các thao tác `git commit` và `git push` do chủ repository thực hiện.
