FROM node:20-alpine

WORKDIR /app

# Copy package dependencies
COPY package.json package-lock.json ./

# Install packages (using npm install to resolve lock file warnings cleanly)
RUN npm install

# Copy frontend source files
COPY . .

# Expose port
EXPOSE 3000

# Start development server
CMD ["npm", "start"]
