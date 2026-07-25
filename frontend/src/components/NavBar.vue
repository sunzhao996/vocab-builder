<template>
  <nav class="nav-bar">
    <router-link to="/" class="nav-item">首页</router-link>
    <router-link to="/review" class="nav-item">复习</router-link>
    <router-link to="/books" class="nav-item">词库</router-link>
  </nav>
</template>

<style scoped>
.nav-bar {
  position: fixed; bottom: 0; left: 50%; transform: translateX(-50%);
  max-width: 480px; width: 100%;
  display: flex; background: #fff; border-top: 1px solid #eee;
}
.nav-item {
  flex: 1; text-align: center; padding: 12px 0; text-decoration: none;
  color: #999; font-size: 14px; transition: color 0.2s;
}
.nav-item:hover, .nav-item.router-link-active { color: #4a90d9; }
</style>
