# Ứng dụng giấu tin văn bản trong âm thanh bằng LSB

## 1. Giới thiệu

README này mô tả mục tiêu, phạm vi, kiến trúc và cách các chức năng của hệ thống phối hợp với nhau. Tài liệu được dùng để các thành viên trong nhóm cùng hiểu thiết kế trước khi triển khai và tích hợp các module.

### 1.1. Tổng quan

Hệ thống cho phép giấu thông tin dạng văn bản trong tệp âm thanh WAV bằng kỹ thuật LSB (Least Significant Bit). Văn bản được mã hóa theo UTF-8 thành dữ liệu nhị phân, sau đó nhúng vào các bit ít quan trọng nhất của mẫu âm thanh. Tệp sau khi nhúng vẫn giữ định dạng WAV và có thể phát bình thường.

Người dùng có thể tải tệp đã nhúng lên để trích xuất văn bản. Hệ thống cũng hỗ trợ so sánh tín hiệu âm thanh trước và sau khi nhúng bằng các chỉ số MSE, PSNR và biểu đồ dạng sóng.

### 1.2. Mục tiêu

- **OBJ01 – Nhúng thông tin:** Nhúng văn bản vào tệp WAV bằng LSB.
- **OBJ02 – Trích xuất thông tin:** Khôi phục chính xác văn bản đã nhúng khi tệp chưa bị thay đổi.
- **OBJ03 – Bảo toàn chất lượng âm thanh:** Hạn chế thay đổi tín hiệu sau khi nhúng.
- **OBJ04 – Đánh giá chất lượng:** Tính MSE và PSNR giữa âm thanh gốc và âm thanh sau khi nhúng.
- **OBJ05 – Hỗ trợ thao tác:** Cung cấp giao diện để nhúng, trích xuất và xem kết quả đánh giá.

### 1.3. Phạm vi và giới hạn

Phạm vi hệ thống:

- Nhận tệp WAV PCM 16-bit.
- Nhận văn bản tiếng Việt và tiếng Anh, mã hóa theo UTF-8.
- Dùng một bit LSB trên mỗi mẫu âm thanh để nhúng dữ liệu.
- Kiểm tra sức chứa, tạo tệp WAV mới, trích xuất văn bản và đánh giá chất lượng âm thanh.

Giới hạn:

- Chỉ xử lý dữ liệu bí mật dạng văn bản và tệp WAV PCM 16-bit.
- Sử dụng phương pháp LSB cơ bản.
- Hướng đến ứng dụng chạy trên máy tính cá nhân.
- Tệp đầu vào không bị ghi đè khi xuất tệp đã nhúng.

### 1.4. Công nghệ dự kiến

| Thành phần | Công nghệ |
|---|---|
| Ngôn ngữ | Python |
| Giao diện | Streamlit |
| Xử lý mẫu âm thanh | NumPy, SoundFile |
| Trực quan hóa | Matplotlib |
| Định dạng âm thanh | WAV PCM 16-bit |
| Kỹ thuật giấu tin | LSB |

## 2. Người dùng và chức năng

### 2.1. Đối tượng sử dụng

Người dùng trực tiếp thao tác với ứng dụng để tải âm thanh, nhập văn bản, nhúng hoặc trích xuất tin, tải kết quả và xem đánh giá chất lượng.

### 2.2. Danh sách yêu cầu chức năng

| Mã | Chức năng | Mô tả |
|---|---|---|
| FR01 | Tải tệp âm thanh | Tải tệp WAV từ máy tính và kiểm tra khả năng đọc. |
| FR02 | Nhập văn bản bí mật | Nhận văn bản cần giấu; không cho nhúng nếu nội dung trống. |
| FR03 | Kiểm tra dung lượng | Kiểm tra âm thanh có đủ sức chứa toàn bộ thông điệp và thông tin phụ trợ không. |
| FR04 | Nhúng tin | Mã hóa văn bản thành bit, thêm thông tin nhận diện và độ dài, rồi nhúng bằng LSB. |
| FR05 | Xuất tệp âm thanh | Tạo và cho phép tải tệp WAV sau khi nhúng. |
| FR06 | Tải tệp cần giải mã | Tải tệp WAV đã nhúng và kiểm tra định dạng, khả năng đọc. |
| FR07 | Trích xuất tin | Đọc dữ liệu LSB và khôi phục văn bản UTF-8. |
| FR08 | Đánh giá chất lượng | Tính MSE và PSNR giữa tín hiệu gốc và tín hiệu sau khi nhúng. |
| FR09 | Hiển thị kết quả | Hiển thị thông báo, văn bản khôi phục, thông tin dung lượng, chỉ số và biểu đồ phù hợp. |

## 3. Kiến trúc hệ thống

Hệ thống được chia thành bốn tầng để tách biệt giao diện, nghiệp vụ, thao tác âm thanh và thư viện hỗ trợ.

| Tầng | Trách nhiệm | Module / công nghệ |
|---|---|---|
| Giao diện người dùng | Nhận tệp và văn bản, gọi chức năng, hiển thị kết quả | Streamlit (app.py) |
| Xử lý nghiệp vụ | Nhúng, trích xuất và đánh giá chất lượng | Encoder, Decoder, Evaluation |
| Xử lý âm thanh | Kiểm tra định dạng; đọc, ghi và quản lý mẫu âm thanh | Audio Utils |
| Thư viện hỗ trợ | Xử lý mảng, đọc ghi WAV và vẽ biểu đồ | NumPy, SoundFile, Matplotlib |

### 3.1. Tổ chức module

| Module | Tệp dự kiến | Trách nhiệm |
|---|---|---|
| Giao diện | app.py | Cung cấp các thao tác tải tệp, nhập văn bản, nhúng, trích xuất và xem kết quả. |
| Encoder | core/encoder.py | Chuyển văn bản UTF-8 thành bit, kiểm tra dung lượng và nhúng dữ liệu bằng LSB. |
| Decoder | core/decoder.py | Kiểm tra phần nhận diện, đọc độ dài, trích xuất bit và giải mã UTF-8. |
| Audio Utils | core/audio/audio_utils.py | Đọc, kiểm tra và ghi dữ liệu âm thanh WAV. |
| Evaluation | evaluation/evaluation.py | Tính MSE, PSNR và tạo biểu đồ so sánh. |

### 3.2. Sơ đồ thành phần

Sơ đồ dưới đây thể hiện quan hệ dự kiến giữa các module. Khối PlantUML có thể sao chép vào công cụ PlantUML để kết xuất thành hình.

~~~plantuml
@startuml
package "Audio Steganography System" {
    component "Streamlit UI\n(app.py)" as UI

    package "Core" {
        component "Encoder\n(core/encoder.py)" as Encoder
        component "Decoder\n(core/decoder.py)" as Decoder
    }

    package "Audio Processing" {
        component "Audio Utils\n(core/audio/audio_utils.py)" as Audio
    }

    package "Evaluation" {
        component "Evaluation\n(evaluation/evaluation.py)" as Eval
    }
}

component "NumPy" as Numpy
component "SoundFile" as SF
component "Matplotlib" as MPL

UI --> Encoder
UI --> Decoder
UI --> Eval
UI --> Audio
Encoder --> Audio
Decoder --> Audio
Eval --> Audio
Audio --> Numpy
Audio --> SF
Eval --> Numpy
Eval --> MPL
@enduml
~~~

### 3.3. Quy ước dữ liệu

1. Magic Header là b"STEG" (4 byte).
2. Độ dài là 4 byte, unsigned, big-endian, tính theo số byte UTF-8.
3. Thứ tự nhúng: header, độ dài, nội dung. Bit cao ghi trước.
4. Mỗi mẫu chứa 1 bit, duyệt xen kẽ kênh L, R, L, R…
5. Sức chứa nội dung (byte): max(0, (số_frame × số_kênh − 64) // 8).
6. Độ dài hợp lệ khi 1 ≤ độ dài ≤ sức chứa.
7. Hỗ trợ cả mono và stereo.

### 3.4. Giao tiếp giữa các module

```python
# audio_utils.py
read_wav(data: bytes) -> tuple[np.ndarray, int]   # int16, (frames, channels), sample_rate
write_wav(samples: np.ndarray, sample_rate: int) -> bytes   # PCM_16

# encoder.py, decoder.py
encode(wav: bytes, text: str) -> tuple[bytes, dict]  # used_bytes, capacity_bytes, remaining_bytes
decode(wav: bytes) -> str

# evaluation.py
evaluate(original: bytes, stego: bytes) -> dict      # mse, psnr, figure
```

`read_wav` kiểm tra tệp là WAV PCM_16, đọc với `dtype="int16"`, `always_2d=True`.

Các lỗi đặt trong `core/errors.py`:

| Lỗi | Khi nào |
|---|---|
| InvalidAudioError | Tệp không đọc được hoặc không phải WAV PCM 16-bit |
| EmptyMessageError | Văn bản trống |
| CapacityError | Văn bản vượt sức chứa |
| NoMessageError | Không có Magic Header (kể cả tệp quá ngắn) |
| CorruptDataError | Độ dài hoặc dữ liệu UTF-8 không hợp lệ |
| IncompatibleSignalError | Hai tín hiệu không so sánh được |

`used_bytes` là số byte UTF-8 của nội dung (không tính 8 byte header và độ dài); `remaining_bytes = capacity_bytes − used_bytes`.

## 4. Luồng xử lý

### 4.1. Nhúng tin (Encode)

1. Người dùng tải tệp WAV và nhập văn bản.
2. Giao diện chuyển yêu cầu đến Encoder.
3. Encoder dùng Audio Utils để đọc và kiểm tra dữ liệu âm thanh.
4. Encoder mã hóa văn bản UTF-8 thành bit, tính dung lượng cần thiết và kiểm tra sức chứa.
5. Nếu đủ chỗ, Encoder nhúng phần nhận diện, độ dài thông điệp và nội dung bằng LSB.
6. Audio Utils ghi dữ liệu thành tệp WAV mới.
7. Giao diện thông báo kết quả và cho phép tải tệp.

#### Đầu vào, xử lý và đầu ra

- **Đầu vào:** Tệp WAV PCM 16-bit và văn bản cần giấu.
- **Xử lý:** Kiểm tra tệp; mã hóa UTF-8; tính số bit cần dùng; kiểm tra dung lượng; nhúng bằng LSB.
- **Đầu ra:** Tệp WAV mới, trạng thái xử lý, dung lượng đã dùng và dung lượng còn lại.

#### Sơ đồ hoạt động

~~~plantuml
@startuml
start
:Người dùng tải tệp WAV;
:Người dùng nhập văn bản bí mật;
if (Văn bản trống?) then (Có)
    :Yêu cầu nhập văn bản;
    stop
else (Không)
endif
:Kiểm tra định dạng WAV PCM 16-bit;

if (Tệp hợp lệ?) then (Có)
    :Mã hóa văn bản UTF-8;
    :Chuyển văn bản thành chuỗi bit;
    :Tính dung lượng cần thiết;
    :Kiểm tra dung lượng âm thanh;
    if (Đủ dung lượng?) then (Có)
        :Nhúng Magic Header;
        :Nhúng độ dài thông điệp;
        :Nhúng dữ liệu văn bản bằng LSB;
        :Tạo tệp WAV mới;
        :Hiển thị kết quả và dung lượng;
        :Cho phép tải tệp WAV;
    else (Không)
        :Thông báo không đủ dung lượng;
    endif
else (Không)
    :Thông báo định dạng tệp không hợp lệ;
endif

stop
@enduml
~~~

#### Sơ đồ tuần tự

~~~plantuml
@startuml
actor User
boundary "Streamlit UI" as UI
control "Encoder" as Encoder
entity "Audio Utils" as Audio

User -> UI: Tải tệp WAV
UI -> Audio: Kiểm tra định dạng WAV
Audio --> UI: Kết quả kiểm tra

break Tệp không hợp lệ
    UI --> User: Báo lỗi định dạng
end

User -> UI: Nhập văn bản bí mật
User -> UI: Nhấn nút Encode

break Văn bản trống
    UI --> User: Yêu cầu nhập văn bản
end

UI -> Encoder: encode(wav, text)

Encoder -> Audio: Đọc dữ liệu âm thanh
Audio --> Encoder: Audio samples

Encoder -> Encoder: Mã hóa UTF-8
Encoder -> Encoder: Chuyển thành chuỗi bit
Encoder -> Encoder: Kiểm tra dung lượng

alt Đủ dung lượng
    Encoder -> Encoder: Nhúng Magic Header
    Encoder -> Encoder: Nhúng độ dài thông điệp
    Encoder -> Encoder: Nhúng dữ liệu bằng LSB

    Encoder -> Audio: write_wav(samples, sample_rate)
    Audio --> Encoder: Dữ liệu WAV mới (bytes)
    Encoder --> UI: Trả về tệp WAV và thông tin
    UI --> User: Hiển thị thành công và nút tải tệp

else Không đủ dung lượng
    Encoder --> UI: Trả về lỗi dung lượng
    UI --> User: Hiển thị thông báo lỗi
end

@enduml
~~~

### 4.2. Trích xuất tin (Decode)

1. Người dùng tải lên tệp WAV đã nhúng tin.
2. Giao diện chuyển dữ liệu đến Decoder.
3. Decoder kiểm tra định dạng, đọc các bit đầu tiên và xác thực Magic Header.
4. Decoder đọc độ dài thông điệp, lấy số bit tương ứng và ghép thành byte.
5. Decoder giải mã dữ liệu UTF-8 và trả nội dung cho giao diện.
6. Giao diện hiển thị văn bản khôi phục hoặc thông báo lỗi phù hợp.

#### Đầu vào, xử lý và đầu ra

- **Đầu vào:** Tệp WAV PCM 16-bit đã được nhúng bằng hệ thống.
- **Xử lý:** Kiểm tra định dạng và phần nhận diện; xác thực độ dài; trích xuất LSB; giải mã UTF-8.
- **Đầu ra:** Văn bản được khôi phục hoặc thông báo lỗi nếu không tìm thấy dữ liệu hợp lệ.

#### Sơ đồ hoạt động

~~~plantuml
@startuml
start
:Người dùng tải tệp WAV đã nhúng tin;
:Kiểm tra định dạng tệp;

if (Tệp hợp lệ?) then (Có)
    :Đọc các bit LSB đầu tiên;
    :Kiểm tra Magic Header;
    if (Magic Header hợp lệ?) then (Có)
        :Đọc và kiểm tra độ dài thông điệp;
        if (Độ dài hợp lệ?) then (Có)
            :Trích xuất các bit LSB;
            :Ghép các bit thành byte;
            :Giải mã dữ liệu UTF-8;
            if (UTF-8 hợp lệ?) then (Có)
                :Hiển thị văn bản được khôi phục;
                :Thông báo trích xuất thành công;
            else (Không)
                :Thông báo dữ liệu UTF-8 không hợp lệ;
            endif
        else (Không)
            :Thông báo độ dài thông điệp không hợp lệ;
        endif
    else (Không)
        :Thông báo không tìm thấy dữ liệu hợp lệ;
    endif
else (Không)
    :Thông báo định dạng tệp không hợp lệ;
endif

stop
@enduml
~~~

#### Sơ đồ tuần tự

~~~plantuml
@startuml
actor User
boundary "Streamlit UI" as UI
control "Decoder" as Decoder
entity "Audio Utils" as Audio

User -> UI: Tải tệp stego.wav
User -> UI: Nhấn nút Decode

UI -> Decoder: decode(wav)

Decoder -> Audio: Đọc dữ liệu âm thanh
Audio --> Decoder: Audio samples hoặc lỗi định dạng

break Tệp không hợp lệ
    Decoder --> UI: Trả về lỗi định dạng
    UI --> User: Hiển thị thông báo lỗi
end

Decoder -> Decoder: Đọc Magic Header

alt Magic Header hợp lệ
    Decoder -> Decoder: Đọc độ dài thông điệp
    Decoder -> Decoder: Kiểm tra độ dài

    alt Độ dài hợp lệ
        Decoder -> Decoder: Trích xuất các bit LSB
        Decoder -> Decoder: Ghép thành các byte
        Decoder -> Decoder: Giải mã UTF-8

        alt UTF-8 hợp lệ
            Decoder --> UI: Trả về văn bản
            UI --> User: Hiển thị nội dung bí mật
        else UTF-8 không hợp lệ
            Decoder --> UI: Trả về lỗi dữ liệu
            UI --> User: Hiển thị thông báo lỗi
        end

    else Độ dài không hợp lệ
        Decoder --> UI: Trả về lỗi dữ liệu
        UI --> User: Hiển thị thông báo lỗi
    end

else Magic Header không hợp lệ
    Decoder --> UI: Trả về lỗi không tìm thấy tin
    UI --> User: Hiển thị thông báo lỗi
end

@enduml
~~~

### 4.3. Đánh giá chất lượng âm thanh

1. Nhận tín hiệu âm thanh gốc và tín hiệu sau khi nhúng.
2. Kiểm tra hai tín hiệu có cùng số mẫu, số kênh và cách sắp xếp mẫu.
3. So sánh các mẫu tương ứng, tính MSE và PSNR.
4. Tạo biểu đồ dạng sóng và hiển thị chỉ số.

#### Đầu vào, xử lý và đầu ra

- **Đầu vào:** Tín hiệu gốc và tín hiệu sau khi nhúng có cùng cấu trúc để so sánh.
- **Xử lý:** So sánh các mẫu tương ứng; tính MSE và PSNR.
- **Đầu ra:** MSE, PSNR (dB) và biểu đồ so sánh. Nếu MSE bằng 0, PSNR là vô cùng.
- MSE = mean((x − y)²), PSNR = 10·log10(32767² / MSE), chuyển mẫu sang float64 trước khi trừ.
- Tệp gốc và tệp đã nhúng lấy từ lần Encode gần nhất (st.session_state).

#### Sơ đồ hoạt động

~~~plantuml
@startuml
start
:Nhận tín hiệu âm thanh gốc;
:Nhận tín hiệu âm thanh sau khi nhúng;
:Kiểm tra số mẫu, số kênh và cách sắp xếp;

if (Hai tín hiệu tương thích?) then (Có)
    :So sánh từng mẫu âm thanh;
    :Tính MSE;
    if (MSE = 0?) then (Có)
        :PSNR = vô cùng;
    else (Không)
        :Tính PSNR (dB);
    endif
    :Tạo biểu đồ dạng sóng và hiệu hai tín hiệu;
    :Hiển thị MSE, PSNR và biểu đồ;
else (Không)
    :Thông báo không thể so sánh hai tín hiệu;
endif

stop
@enduml
~~~

#### Sơ đồ tuần tự

~~~plantuml
@startuml
actor User
boundary "Streamlit UI" as UI
control "Evaluation" as Eval
entity "Audio Utils" as Audio

User -> UI: Yêu cầu đánh giá chất lượng

UI -> Eval: evaluate(original, stego)

Eval -> Audio: Kiểm tra hai tín hiệu
Audio --> Eval: Kết quả kiểm tra

alt Hai tín hiệu tương thích
    Eval -> Eval: Tính MSE
    Eval -> Eval: Tính PSNR
    Eval -> Eval: Tạo biểu đồ (dạng sóng và hiệu hai tín hiệu)

    Eval --> UI: MSE, PSNR, figure
    UI --> User: Hiển thị kết quả đánh giá

else Hai tín hiệu không tương thích
    Eval --> UI: Trả về lỗi
    UI --> User: Hiển thị thông báo lỗi
end

@enduml
~~~

## 5. Quy tắc nghiệp vụ

| Mã | Quy tắc | Nội dung |
|---|---|---|
| BR01 | Định dạng âm thanh | Chỉ chấp nhận WAV PCM 16-bit. |
| BR02 | Dữ liệu bí mật | Văn bản được chuyển đổi theo chuẩn UTF-8. |
| BR03 | Phương pháp nhúng | Dùng một bit LSB trên mỗi mẫu âm thanh. |
| BR04 | Dung lượng | Chỉ nhúng khi âm thanh đủ chỗ cho thông điệp và thông tin phụ trợ. |
| BR05 | Nhận diện thông điệp | Thông điệp phải có phần nhận diện để xác định dữ liệu do hệ thống tạo. |
| BR06 | Độ dài thông điệp | Lưu độ dài dữ liệu để Decoder xác định điểm kết thúc. |
| BR07 | Trích xuất | Chỉ trích xuất khi phần nhận diện hợp lệ và dữ liệu đủ độ dài. |
| BR08 | Bảo toàn tệp gốc | Xuất tệp mới, không ghi đè tệp âm thanh ban đầu. |

## 6. Yêu cầu phi chức năng

| Mã | Nhóm | Mô tả |
|---|---|---|
| NFR01 | Hiệu năng | Xử lý tệp WAV trong thời gian hợp lý với dung lượng phù hợp. |
| NFR02 | Tính chính xác | Văn bản trích xuất trùng với văn bản ban đầu nếu tệp không bị thay đổi. |
| NFR03 | Tương thích | Hỗ trợ WAV PCM 16-bit trong phạm vi đã xác định. |
| NFR04 | Dễ sử dụng | Giao diện rõ ràng, dễ thao tác và có hướng dẫn. |
| NFR05 | Ổn định | Báo lỗi khi tệp không hợp lệ, dữ liệu vượt sức chứa hoặc xử lý thất bại. |
| NFR06 | Toàn vẹn dữ liệu | Không ghi đè tệp âm thanh đầu vào khi xuất kết quả. |

## 7. Điều kiện nghiệm thu

| Mã | Điều kiện |
|---|---|
| AC01 | Tải lên được tệp WAV PCM 16-bit hợp lệ. |
| AC02 | Nhúng được văn bản tiếng Việt có dấu. |
| AC03 | Xuất được tệp WAV sau khi nhúng tin. |
| AC04 | Trích xuất chính xác văn bản ban đầu. |
| AC05 | Thông báo khi nội dung vượt quá dung lượng cho phép. |
| AC06 | Thông báo khi tệp không có thông tin nhận diện hợp lệ. |
| AC07 | Tính được MSE và PSNR khi có đủ dữ liệu để so sánh. |
| AC08 | Hiển thị được biểu đồ so sánh tín hiệu âm thanh. |

## 8. Sơ đồ ca sử dụng

~~~plantuml
@startuml
left to right direction

actor "Người dùng" as User

rectangle "Hệ thống giấu tin âm thanh LSB" {
    usecase "Tải tệp âm thanh WAV" as UC1
    usecase "Nhập văn bản bí mật" as UC2
    usecase "Kiểm tra dung lượng chứa" as UC3
    usecase "Nhúng tin (Encode)" as UC4
    usecase "Tải xuống tệp WAV đã nhúng" as UC5
    usecase "Tải tệp WAV cần giải mã" as UC6
    usecase "Trích xuất tin (Decode)" as UC7
    usecase "Hiển thị văn bản khôi phục" as UC8
    usecase "Đánh giá chất lượng âm thanh" as UC9
    usecase "Tính MSE và PSNR" as UC10
    usecase "Hiển thị biểu đồ so sánh" as UC11
}

User --> UC1
User --> UC2
User --> UC4
User --> UC5
User --> UC6
User --> UC7
User --> UC8
User --> UC9

UC4 .> UC3 : <<include>>
UC4 .> UC1 : <<include>>
UC4 .> UC2 : <<include>>
UC7 .> UC6 : <<include>>
UC9 .> UC10 : <<include>>
UC9 .> UC11 : <<include>>
@enduml
~~~
