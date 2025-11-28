FROM ubuntu:latest

RUN apt update -y
RUN apt install freeradius freeradius-postgresql -y
RUN rm etc/freeradius/3.0/mods-enabled/mschap

COPY ./radiusd.conf /etc/freeradius/3.0/radiusd.conf

COPY ./sites-available/default /etc/freeradius/3.0/sites-available/default

RUN rm /etc/freeradius/3.0/sites-enabled/default

COPY ./sites-available/tls /etc/freeradius/3.0/sites-available/tls
COPY ./mods-available/sql /etc/freeradius/3.0/mods-available/sql
RUN touch /etc/freeradius/3.0/mods-config/sql/counter.conf
COPY ./mods-available/mschap /etc/freeradius/3.0/mods-available/mschap

COPY ./clients.conf /etc/freeradius/3.0/clients.conf

COPY ./entrypoint.sh /etc/freeradius/entrypoint.sh 

RUN ln -s /etc/freeradius/3.0/mods-available/sql /etc/freeradius/3.0/mods-enabled/sql
RUN ln -s /etc/freeradius/3.0/mods-available/mschap /etc/freeradius/3.0/mods-enabled/mschap
RUN ln -s /etc/freeradius/3.0/sites-available/tls /etc/freeradius/3.0/sites-enabled/tls
RUN ln -s /etc/freeradius/3.0/sites-available/default /etc/freeradius/3.0/sites-enabled/default

RUN mkdir -p /etc/pki/tls/private
RUN mkdir -p /etc/pki/tls/certs
RUN mkdir -p /etc/pki/tls/ca

EXPOSE 1812/udp
EXPOSE 1813/udp
EXPOSE 2083/tcp

ENTRYPOINT ["/etc/freeradius/entrypoint.sh"]