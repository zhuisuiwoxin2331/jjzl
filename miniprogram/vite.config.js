import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  base: './',
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    minify: 'terser',
    terserOptions: {
      compress: {
        drop_console: true
      }
    }
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src')
    }
  },
  server: {
    port: 8080,
    host: '0.0.0.0',  // 绑定到所有网络接口，允许局域网访问
    proxy: {
      // 将 /api 开头的请求代理到后端服务
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false,
        configure: (proxy) => {
          proxy.on('proxyReq', (proxyReq, req, res) => {
            // 传递真实客户端IP
            if (req.socket && req.socket.remoteAddress) {
              proxyReq.setHeader('X-Forwarded-For', req.socket.remoteAddress)
              proxyReq.setHeader('X-Real-IP', req.socket.remoteAddress)
            }
          })
        }
      }
    }
  }
})
