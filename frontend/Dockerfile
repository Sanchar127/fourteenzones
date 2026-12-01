FROM node:22-slim

WORKDIR /app

# Copy package files and install dependencies
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

# Copy application code
COPY frontend/ .

# Build the application
RUN npm run build

EXPOSE 3000

CMD ["npm", "start"]
