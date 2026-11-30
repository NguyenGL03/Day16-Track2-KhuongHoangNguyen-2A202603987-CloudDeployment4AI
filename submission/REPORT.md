# Báo cáo Day 16 · Triển khai chatbot trên cloud

## Lượt chạy

| Trường | Giá trị |
| --- | --- |
| Họ tên và MSSV |  Khương Hoàng Nguyên · `2A202603987` |
| Cloud và cách triển khai | AWS cá nhân · CLI |
| Tên lab và Region | `day16-2a202603987` · `ap-southeast-2` (Sydney) |
| Release, provider và model | `v1` · `deepinfra` · `deepseek-ai/DeepSeek-V4.1-Flash-1017` |
| Image digest | `sha256:648d5645a7b891ebd08d986279981a297e8f7cd4176568bbd9271bde3f048662` |

CP0 đã xác minh IAM user `day16-2A202603987` bằng STS, policy `AdministratorAccess`, Docker Engine và Buildx cho `linux/amd64`, IPv4 công cộng `/32` và cấu hình DeepInfra. Tài khoản cá nhân có một Budget với ba cảnh báo.

## Deploy và kiểm chứng API

Đã chạy `./aws/lab.sh create-secret` để tạo secret `day16/day16-2a202603987/llm-api-key/deepinfra` trong AWS Secrets Manager. Stack xác nhận `KeyStore=secretsmanager`.

```text
Deployed v1 (sha256:648d5645a7b891ebd08d986279981a297e8f7cd4176568bbd9271bde3f048662). Run aws/lab.sh endpoint to get the task URL.
```

ECS Fargate báo rollout `COMPLETED` với 1/1 task `RUNNING` và `HEALTHY`. Digest của task khớp image mang tag `v1` trong ECR.

CP2 đã chạy `./aws/lab.sh verify` qua cổng `8080`.

```text
DAY16_SMOKE {"status": "ok", "version": "v1", "model": "deepseek-ai/DeepSeek-V4.1-Flash-1017", "provider": "deepinfra", "request_id": "320063644bd94200824ab00471f8871f", "reply": "Theo ghi chú Day 16, các bước triển khai chatbot lên cloud là:\n\n**AWS:**\n1. Build Docker image của chatbot\n2. Push image lên **ECR** (nơi lưu trữ image)\n3. Tạo service trên **ECS** để điều phối (schedule) service\n4. Dùng **Fargate** làm compute (không cần quản lý server)\n5. Gửi log về **CloudWatch** để theo dõi\n\n**Google Cloud:**\n1. Build Docker image\n2. Push image lên **Artifact Registry**\n3. Deploy container lên **Cloud Run** để phục vụ (serve)\n4. Gửi log về **Cloud Logging**\n\nĐiểm chung: image → registry → dịch vụ chạy container → logging. Bạn có muốn mình nói thêm về phần xử lý secrets (API key cho chatbot) không?"}
```

## Đối chiếu log

Chạy `./aws/lab.sh logs` và đối chiếu với `request_id` trong `DAY16_SMOKE`.

```text
2026-11-30T10:29:13.401000+00:00 ecs/chatbot/b78e8bd2647b471e844081cf4e588385 INFO:     chat_ok request_id=320063644bd94200824ab00471f8871f version=v1 latency_ms=8512 tool_calls=2
```

Request ID khớp CP2, release `v1`, thời gian xử lý `8512 ms` (8,512 giây) và `2` lượt gọi tool.

## Danh tính, đường request và secret

- **Danh tính triển khai và runtime.** AWS CLI dùng IAM user `day16-2A202603987` để triển khai. ECS dùng task execution role do CloudFormation tạo để kéo image từ ECR, ghi CloudWatch Logs và đọc secret của lab.
- **Đường request.** WSL gửi HTTP đến public IPv4 của task Fargate qua TCP `8080`. Security group chỉ cho phép IPv4 `/32` đã cấu hình. FastAPI nhận request và gọi DeepInfra qua HTTPS.
- **Cách cấp key.** Key được lưu trong AWS Secrets Manager. Khi task khởi động, ECS đọc secret theo ARN trong task definition rồi đưa giá trị vào biến môi trường `LLM_API_KEY` của container.

## Dọn tài nguyên

Đã dọn lab `day16-2a202603987` tại `ap-southeast-2` bằng `./aws/lab.sh destroy`. Kiểm tra lại bằng CloudFormation xác nhận stack đã bị xóa.

```text
cleanup_ok lab=day16-2a202603987
```

Đã chạy `aws secretsmanager delete-secret --region "$AWS_REGION" --secret-id "$AWS_LLM_SECRET_ARN"` với secret của lab. Secrets Manager xác nhận lịch xóa.

```json
{
    "Name": "day16/day16-2a202603987/llm-api-key/deepinfra",
    "DeletionDate": "2026-12-30T17:52:55.240000+07:00"
}
```

Access key dùng riêng cho IAM user của lab đã được vô hiệu hóa và xóa. Một phiên AWS riêng đã xác nhận key không còn trong danh sách IAM. Bản sao key trong cấu hình CLI cục bộ cũng đã được xóa.

## L4 · Phát hành và quay lui

| Bước | Kiểm tra | Kết quả |
| --- | --- | --- |
| Trước khi phát hành | `GET /version` | `v1` |
| `./aws/lab.sh deploy v2` | `GET /version` và `./aws/lab.sh verify` | `v2`, `status: ok` |
| `./aws/lab.sh deploy v1` | ECS task definition và log khởi động | `v1`, rollout `COMPLETED`, 1/1 task `HEALTHY` |

Cả hai tag ECR dùng image digest `sha256:648d5645a7b891ebd08d986279981a297e8f7cd4176568bbd9271bde3f048662`. Lượt thử thay release trong cấu hình ECS và giữ nguyên nội dung image.

```text
DAY16_SMOKE {"status": "ok", "version": "v2", "model": "deepseek-ai/DeepSeek-V4.1-Flash-1017", "provider": "deepinfra", "request_id": "ba2c78d8f339493c9fd966243997f0db", "reply": "Theo ghi chú Day 16, quy trình triển khai chatbot trên cloud gồm các bước sau:\n\n**Trên AWS:**\n1. Đóng gói chatbot thành Docker image và đẩy lên **ECR**.\n2. Dùng **ECS** để điều phối service, chạy trên **Fargate** (không cần quản lý server).\n3. Gửi log về **CloudWatch** để theo dõi.\n\n**Trên Google Cloud:**\n1. Đẩy image lên **Artifact Registry**.\n2. Triển khai container bằng **Cloud Run**.\n3. Log được thu về **Cloud Logging**.\n\n**Về secrets (dùng chung cho cả hai nền tảng):**\n- Cấp credentials lúc container khởi động.\n- Không để giá trị bí mật nằm trong image hay trong log ứng dụng."}
```

CloudWatch ghi nhận cùng request ID cho release `v2`.

```text
2026-11-30T10:40:34.775000+00:00 ecs/chatbot/c2e74984379648ef838cbd55c747c772 INFO:     chat_ok request_id=ba2c78d8f339493c9fd966243997f0db version=v2 latency_ms=3116 tool_calls=3
```

Sau khi deploy lại, task definition ghi `APP_VERSION=v1`. CloudWatch ghi dòng khởi động của task đang chạy.

```text
2026-11-30T10:46:37 INFO:     agent_ready version=v1 provider=deepinfra model=deepseek-ai/DeepSeek-V4.1-Flash-1017
```

Gọi `GET /version` sau khi quay lui bị timeout từ Windows và WSL, kể cả sau khi ECS thay task. Bằng chứng phiên bản sau khi quay lui đến từ cấu hình và log của task đang chạy.

## Lỗi đã gặp

Lần gọi `/healthz` từ WSL ngay sau CP1 bị timeout. Khi chạy lại CP2, endpoint qua cổng `8080` truy cập được và smoke test trả `status: ok`.
