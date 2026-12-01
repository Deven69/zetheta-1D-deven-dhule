# Refresh this pin with: docker buildx imagetools inspect golang:1.23-alpine
FROM golang:1.23-alpine@sha256:383395b794dffa5b53012a212365d40c8e37109a626ca30d6151c8348d380b5f AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
# Build a static binary so the runtime image needs no shell or shared libraries.
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/service ./cmd/service

# Refresh this pin with: docker buildx imagetools inspect gcr.io/distroless/static-debian12:nonroot
FROM gcr.io/distroless/static-debian12:nonroot@sha256:afa5c872c891853ca7fcf1f12c3edb23f7eeef36189728842dd51042ff57f7ab
# Copy only the compiled service into the minimal runtime image.
COPY --from=build --chown=65532:65532 /out/service /service
# Use the explicit non-root numeric UID/GID from the distroless nonroot account.
USER 65532:65532
# Declare the service port; this does not expose it outside the cluster.
EXPOSE 8443
ENTRYPOINT ["/service"]
