<template>
  <router-view />
</template>

<script setup lang="ts">
</script>

<style lang="scss">
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

:root {
  --bg-primary: #F5F5DC;
  --bg-secondary: #E0F7FA;
  --bg-card: #FFFFFF;
  --accent-color: #81D4FA;
  --accent-dark: #4FC3F7;
  --text-primary: #3E2723;
  --text-secondary: #6D4C41;
  --text-muted: #A1887F;
  --shadow-light: 0 2px 12px rgba(0, 0, 0, 0.08);
  --shadow-medium: 0 4px 20px rgba(0, 0, 0, 0.1);
  --shadow-hover: 0 6px 24px rgba(0, 0, 0, 0.12);
  --radius-sm: 8px;
  --radius-md: 10px;
  --radius-lg: 12px;
  --radius-xl: 16px;
  --transition-fast: 0.15s ease-in-out;
  --transition-normal: 0.25s ease-in-out;
  --transition-slow: 0.35s ease-in-out;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: var(--bg-primary);
  color: var(--text-primary);
}

#app {
  width: 100%;
  min-height: 100vh;
}

/* Element Plus 全局样式覆盖 */
.el-card {
  border-radius: var(--radius-lg) !important;
  box-shadow: var(--shadow-light) !important;
  border: none !important;
  transition: all var(--transition-normal);
}

.el-card:hover {
  box-shadow: var(--shadow-hover) !important;
}

.el-button {
  border-radius: var(--radius-md) !important;
  transition: all var(--transition-fast);
}

.el-button:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-light);
}

.el-button:active {
  transform: translateY(0);
}

.el-input__wrapper {
  border-radius: var(--radius-md) !important;
  transition: all var(--transition-fast);
}

.el-input__wrapper:hover {
  box-shadow: var(--shadow-light);
}

.el-input__wrapper.is-focus {
  box-shadow: 0 0 0 2px rgba(129, 212, 250, 0.3);
}

.el-table {
  border-radius: var(--radius-lg);
  overflow: hidden;
}

.el-table__header-wrapper {
  background-color: var(--bg-secondary);
}

.el-table th {
  background-color: var(--bg-secondary) !important;
  color: var(--text-secondary);
  font-weight: 500;
}

.el-table td {
  transition: all var(--transition-fast);
}

.el-table tr:hover td {
  background-color: rgba(129, 212, 250, 0.1);
}

.el-tag {
  border-radius: var(--radius-sm) !important;
}

.el-pagination {
  .el-pager li {
    border-radius: var(--radius-sm);
    transition: all var(--transition-fast);
  }
  
  .el-pager li:hover {
    background-color: var(--bg-secondary);
  }
  
  .el-pager li.is-active {
    background-color: var(--accent-color);
    color: var(--text-primary);
  }
}

.el-menu {
  border-radius: var(--radius-lg);
}

.el-menu-item {
  border-radius: var(--radius-sm);
  transition: all var(--transition-fast);
}

.el-menu-item:hover {
  background-color: rgba(129, 212, 250, 0.15) !important;
}

.el-menu-item.is-active {
  background-color: rgba(129, 212, 250, 0.25) !important;
}

.el-avatar {
  transition: all var(--transition-fast);
}

.el-avatar:hover {
  transform: scale(1.05);
}

.el-dropdown-menu {
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-medium);
}

.el-dropdown-item {
  transition: all var(--transition-fast);
}

.el-dropdown-item:hover {
  background-color: var(--bg-secondary);
}

.el-message-box {
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-medium);
}

.el-message-box__header {
  background-color: var(--bg-secondary);
  border-radius: var(--radius-lg) var(--radius-lg) 0 0;
}

.el-message-box__content {
  padding: 20px;
}
</style>
