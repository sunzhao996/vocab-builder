<template>
  <div id="app-root">
    <router-view :key="$route.fullPath" />
    <nav class="nav-bar">
      <router-link to="/" class="nav-item" active-class="active">
        <span class="nav-icon">📖</span>
        <span class="nav-label">首页</span>
      </router-link>
            <router-link to="/review" class="nav-item" active-class="active">
        <span class="nav-icon">🔄</span>
        <span class="nav-label">复习</span>
      </router-link>
      <router-link to="/difficult" class="nav-item" active-class="active">
        <span class="nav-icon">💪</span>
        <span class="nav-label">生词本</span>
      </router-link>
      <router-link to="/books" class="nav-item" active-class="active">
        <span class="nav-icon">📚</span>
        <span class="nav-label">词库</span>
      </router-link>
    </nav>
  </div>
</template>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
  background: #f5f5f5; color: #333;
}
#app-root {
  max-width: 480px; margin: 0 auto; min-height: 100vh;
  background: #fff; padding-bottom: 64px;
}
.nav-bar {
  position: fixed; bottom: 0; left: 50%; transform: translateX(-50%);
  max-width: 480px; width: 100%;
  display: flex; background: #fff; border-top: 1px solid #eee;
  padding: 6px 0; padding-bottom: max(6px, env(safe-area-inset-bottom));
}
.nav-item {
  flex: 1; display: flex; flex-direction: column; align-items: center;
  padding: 6px 0; text-decoration: none; color: #999; font-size: 11px;
  transition: color 0.15s;
}
.nav-item .nav-icon { font-size: 20px; margin-bottom: 2px; }
.nav-item.active { color: #4a90d9; }
.nav-item:hover { color: #4a90d9; }
</style>