FROM node:22-slim

WORKDIR /app

# Copy package files and install dependencies
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

# Copy application code
COPY frontend/ .

EXPOSE 3000

# Development server with hot reload
CMD ["npm", "run", "dev"]
