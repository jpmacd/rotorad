#!/bin/bash
set -e
PRIVATE_KEY_PATH="/etc/pki/tls/private/freeradius.local.key"
CSR_PATH="/etc/pki/tls/certs/freeradius.local.csr"
CERT_PATH="/etc/pki/tls/certs/freeradius.local.crt"
CA_CERT_PATH="/etc/pki/tls/ca/my_ca.crt"
CA_KEY_PATH="/etc/pki/tls/ca/my_ca.key"
COMMON_NAME="freeradius.local"
CERT_CHAIN_PATH="/etc/pki/tls/certs/freeradius.local-chain.crt"
CA_SERIAL_PATH="/etc/pki/tls/ca/my_ca.srl"
CA_INDEX_PATH="/etc/pki/tls/ca/my_caindex"

# Create a new self-signed CA
echo "STEP: CREATE CA"
if [ ! -f "$CA_CERT_PATH" ]; then
  # Create the CA private key
  openssl genpkey -algorithm RSA -out $CA_KEY_PATH -pkeyopt rsa_keygen_bits:4096
  if [ $? -ne 0 ]; then
    echo "Failed to generate CA private key"
    exit 1
  fi

  # Create the CA certificate (self-signed)
  openssl req -x509 -new -nodes -key $CA_KEY_PATH -sha256 -days 3650 -out $CA_CERT_PATH -subj "/CN=My Custom CA"
  if [ $? -ne 0 ]; then
    echo "Failed to generate CA certificate"
    exit 1
  fi
  echo "CA certificate created at $CA_CERT_PATH"
else
  echo "CA certificate already exists at $CA_CERT_PATH"
fi

# Initialize the serial file and index for the CA
if [ ! -f "$CA_SERIAL_PATH" ]; then
  echo "Serial file not found, creating a new one."
  touch "$CA_SERIAL_PATH"
  echo "01" > "$CA_SERIAL_PATH"  # Start the serial at 01
fi

if [ ! -f "$CA_INDEX_PATH" ]; then
  touch "$CA_INDEX_PATH"  # Initialize the index file
fi

# Create the private key for the certificate
echo "STEP: GEN PRIVATE KEY"
openssl genpkey -algorithm RSA -out $PRIVATE_KEY_PATH -pkeyopt rsa_keygen_bits:4096
if [ $? -ne 0 ]; then
  echo "Failed to generate private key"
  exit 1
fi

# Generate the CSR
echo "STEP: GEN CSR"
openssl req -new -key $PRIVATE_KEY_PATH -out $CSR_PATH -subj "/CN=$COMMON_NAME"
if [ $? -ne 0 ]; then
  echo "Failed to generate CSR"
  exit 1
fi
echo "CSR generated at $CSR_PATH"

# Sign the certificate with the new CA
echo "STEP: SIGN CERT WITH CA"
openssl x509 -req -days 365 -in $CSR_PATH -CA $CA_CERT_PATH -CAkey $CA_KEY_PATH -CAserial $CA_SERIAL_PATH -CAcreateserial -out $CERT_PATH
if [ $? -ne 0 ]; then
  echo "Failed to generate signed certificate"
  exit 1
fi
echo "Certificate signed by CA and generated at $CERT_PATH"

# Create the certificate chain (certificate + CA cert)
cat $CERT_PATH $CA_CERT_PATH > $CERT_CHAIN_PATH
echo "Certificate chain created at $CERT_CHAIN_PATH"

# Set correct permissions
chmod 600 $PRIVATE_KEY_PATH
chmod 644 $CERT_PATH $CERT_CHAIN_PATH
chown freerad:freerad $PRIVATE_KEY_PATH

echo "SSL setup completed successfully"

# Export secrets from files
export SHARED_SECRET=$(cat /run/secrets/SHARED_SECRET)
export DB_HOST=$(cat /run/secrets/DB_HOST)
export DB_USER=$(cat /run/secrets/DB_USER)
export DB_PASSWORD=$(cat /run/secrets/DB_PASSWORD)
export DB_PORT=$(cat /run/secrets/DB_PORT)
export DB_NAME=$(cat /run/secrets/DB_NAME)

freeradius -fxxxxx -l stdout
