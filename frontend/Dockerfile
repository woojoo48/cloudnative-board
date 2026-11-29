FROM nginx:1.25.3-alpine

COPY index.html app.js style.css /usr/share/nginx/html/

# CI가 커밋 SHA를 넣어 준다 (화면 아래쪽에 표시)
ARG APP_VERSION=dev
RUN echo "${APP_VERSION}" > /usr/share/nginx/html/version.txt

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
