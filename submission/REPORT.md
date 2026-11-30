# Báo cáo Day 16 · Triển khai chatbot trên cloud

## Lượt chạy

| Trường | Giá trị |
| --- | --- |
| Cloud và cách triển khai | AWS cá nhân · CLI |
| Tên lab và Region | `day16-personal` · `ap-southeast-2` (Sydney) |
| Release, provider và model | `v1` · `deepinfra` · `deepseek-ai/DeepSeek-V4.1-Flash-1017` |
| Image digest | `sha256:648d5645a7b891ebd08d986279981a297e8f7cd4176568bbd9271bde3f048662` |

CP0 đã xác minh phiên AWS bằng STS, Docker Engine và Buildx cho `linux/amd64`, IPv4 công cộng `/32` và cấu hình DeepInfra.

## Deploy và kiểm chứng API

```text
Deployed v1 (sha256:648d5645a7b891ebd08d986279981a297e8f7cd4176568bbd9271bde3f048662). Run aws/lab.sh endpoint to get the task URL.
```

ECS Fargate báo rollout `COMPLETED` và task `RUNNING`, `HEALTHY` (1/1). Digest của task khớp tag `v1` trong ECR. Gọi từ WSL, `/healthz` trả `{"status":"ok"}` và `/version` trả đúng release, provider và model.

Dán kết quả `DAY16_SMOKE` của lượt chạy này sau khi thực hiện CP2.

## Đối chiếu log

Dán dòng `chat_ok` khớp `request_id`. Ghi lại release và `tool_calls`.

## Danh tính, đường request và secret

Ghi ngắn gọn ai deploy, runtime dùng danh tính nào, request tới container bằng đường nào và runtime nhận key từ đâu.

## Dọn tài nguyên

Ghi lệnh, tên lab và bằng chứng hoàn tất.

## Phần tự chọn hoặc lỗi còn gặp

Nếu có, ghi kết quả `v1 → v2 → v1` hoặc bước bị chặn cùng thông báo lỗi và phần đã xác minh.
