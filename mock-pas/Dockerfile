FROM alpine:3.20

RUN apk add --no-cache openssh-server openssh-sftp-server && \
    adduser -D -u 1001 -h /home/pas -s /sbin/nologin pas && \
    echo "pas:$(head -c 32 /dev/urandom | base64)" | chpasswd

COPY sshd_config /etc/ssh/sshd_config
COPY entrypoint.sh /entrypoint.sh

EXPOSE 22
ENTRYPOINT ["/entrypoint.sh"]
