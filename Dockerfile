FROM nginx:1.27-alpine
COPY app/ /usr/share/nginx/html/
# Make sure nginx can read the files, whatever permissions they had on the host
RUN chmod -R a+rX /usr/share/nginx/html
EXPOSE 80
