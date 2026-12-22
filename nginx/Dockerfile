FROM nginx:1.28-alpine
COPY nginx/nginx.conf /etc/nginx/nginx.conf
COPY frontend /srv/frontend
USER nginx
ENTRYPOINT ["nginx", "-g", "daemon off;"]
