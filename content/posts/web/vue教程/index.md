+++
title = 'Vue教程'
subtitle = ""
date = 2024-05-24T10:16:28+08:00
draft = false
toc = true
series = ["web"]
featureimage = "featured.webp"
+++

## 怎么用这篇

- 全文 Vue 3 + 组合式 API（`<script setup>`）。Vue 2 写法已过时，本文不写。
- 每节末尾的「坑」是自己踩过的，不是文档抄的。
- **不解释原理、不覆盖全部 API**，那些看[官方文档](https://cn.vuejs.org/)。

## 快速开始

```bash
npm create vue@latest      # 交互式选 router / pinia
cd <项目名> && npm install
npm run dev
```

**目录约定**：`views/` 页面级组件（一页一个）· `components/` 可复用零件 · `router/` 路由 · `stores/` 全局状态 · `composables/` 可复用逻辑 · `main.js` 入口（createApp → use → mount）。

**开发顺序**：配路由 → 初始化全局状态 → 全局布局 → `views/` 页面 → 抽 `components/` → 接 API。先立骨架再接数据，返工最少。

## 最小可运行示例

散落的 API 没意义，先看一个完整的。能加、能勾、能筛的待办：

```vue
<!-- src/views/TodoView.vue -->
<script setup>
import { ref, computed } from 'vue'

const draft = ref('')
const filter = ref('all')
const tasks = ref([
  { id: 1, text: '读官方教程', done: true },
  { id: 2, text: '写一个组件', done: false },
])

const visible = computed(() => {
  if (filter.value === 'done') return tasks.value.filter(t => t.done)
  if (filter.value === 'doing') return tasks.value.filter(t => !t.done)
  return tasks.value
})
const remaining = computed(() => tasks.value.filter(t => !t.done).length)

function add() {
  const text = draft.value.trim()
  if (!text) return
  tasks.value.push({ id: Date.now(), text, done: false })
  draft.value = ''
}
function toggle(id) {
  const t = tasks.value.find(x => x.id === id)
  if (t) t.done = !t.done
}
</script>

<template>
  <input v-model.trim="draft" @keyup.enter="add" placeholder="写一件事">
  <button @click="add">添加</button>
  <button @click="filter = 'all'">全部</button>
  <button @click="filter = 'doing'">未完成</button>
  <button @click="filter = 'done'">已完成</button>

  <ul>
    <li v-for="t in visible" :key="t.id">
      <input type="checkbox" :checked="t.done" @change="toggle(t.id)">
      {{ t.text }}
    </li>
  </ul>
  <p v-if="!visible.length">空的</p>
  <p>未完成 {{ remaining }} 条</p>
</template>
```

敲进 `src/views/TodoView.vue`，加一条路由就能跑。**下面每节都是这段的展开。**

## 响应式：ref 与 reactive

```js
const count = ref(0)          // 数字
const name = ref('')          // 字符串
const tasks = ref([])         // 数组
const user = ref({ id: 1 })   // 对象
```

**JS 里读写加 `.value`，模板里不用加。**

```js
count.value++        // JS
```
```html
{{ count }}          <!-- 模板 -->
```

为什么 JS 要包一层：基本类型按值传递，Vue 没法监听裸变量。`ref(0)` 返回 `{ value: 0 }`，拦截 `.value` 的读写来通知视图。

`reactive` 只能装对象/数组，传基本类型会警告并原样返回：

```js
const state = reactive({ count: 0 })   // ok
reactive(0)                            // 警告，返回 0
const { count } = state                // 解构 = 快照，丢响应性
```

**结论：统一用 `ref`。** 它装基本类型行、装对象也深响应，少记一套规则。

> 坑：`const list = ref([])` 之后 `list.push(x)` 报 `list.push is not a function` —— 漏了 `.value`，应为 `list.value.push(x)`。
>
> 坑：`ref` 和 `reactive` 的特性常被记反。正确的是 **ref 接受任何值，reactive 只接受对象**。可以在控制台用 `Vue.isRef(x)` / `Vue.isReactive(x)` 直接判定。

## computed 与 watch

```js
const total = computed(() => price.value * count.value)   // 算出来的值，自动缓存
watch(keyword, (val, old) => { /* 状态变了做一件事 */ })
watch([a, b], ([na, nb]) => {})                            // 监听多个
watch(obj, cb, { immediate: true, deep: true })            // 立刻执行 + 深层
watchEffect(() => fetch(`/api/search?q=${keyword.value}`)) // 自动收集依赖
```

| 想干什么 | 用 |
|---|---|
| 由现有状态算出新值 | `computed` |
| 状态变了要做一件事（请求、存本地、打日志） | `watch` |
| 不知道依赖哪些 | `watchEffect` |

computed 里只"读"，不要改状态、不要发请求。

> 坑：`computed` 和普通函数的唯一区别是**缓存**。模板里写 `computed(() => heavy(list.value))` 是对的，写 `function heavyList()` 每次渲染都重跑。
>
> 坑：`watch` 默认浅比较，监听对象内部属性变化要 `{ deep: true }`，但它会遍历整个对象。

## 模板语法

### 插值

```html
{{ count }}
{{ count > 10 ? '大' : '小' }}
```

只能写表达式，不能写语句。`{{ a++ }}`、`{{ if (x) {} }}` 都是错的——改状态走方法。

### 属性绑定

```html
<div :id="dynamicId"></div>                    <!-- 缩写 v-bind:id -->
<button :disabled="isLoading">提交</button>     <!-- false / null 时属性不渲染 -->
<div v-bind="objectOfAttrs"></div>             <!-- 一次绑多个 -->
```

> 坑：**冒号不能漏。** `id="dynamicId"` 传的是字符串 `"dynamicId"`，`:id="dynamicId"` 才读变量。最高频的错。

### 条件渲染

```html
<div v-if="score >= 90">优秀</div>
<div v-else-if="score >= 60">及格</div>
<div v-else>不及格</div>
```

| | 机制 | 用在哪 |
|---|---|---|
| `v-if` | 真的创建 / 销毁 DOM | 条件少变；需要重新初始化 |
| `v-show` | 一直渲染，只切 `display:none` | 频繁切换（tab、折叠） |

> 坑：用 `v-if` 做 tab 切换，每次切都重新 `onMounted`、重新发请求，用户觉得"慢一下"。

### 列表

```html
<li v-for="item in items" :key="item.id">{{ item.text }}</li>
<li v-for="(item, i) in items" :key="item.id">{{ i }}</li>   <!-- 带下标 -->
<div v-for="(value, key) in obj" :key="key">{{ key }}: {{ value }}</div>
```

`:key` 必须唯一且稳定，用 `id` 不用 `index`。

> 坑：`:key="index"` 在列表增删/排序时 DOM 复用错位——输入框里打的字跳到别的行。有输入框的地方必炸。

### 事件

```html
<button @click="count++">加一</button>
<button @click="say('hello')">传参</button>
<button @click="handler">自动收到 event</button>
```

修饰符（常用）：

```html
<form @submit.prevent="onSubmit">     <!-- 阻止默认行为 -->
<div @click.stop="pick">              <!-- 阻止冒泡 -->
<input @keyup.enter="search">         <!-- 只响应回车 -->
<button @click.once="init">           <!-- 只触发一次 -->
<div @scroll.passive="onScroll">      <!-- 声明不 preventDefault -->
```

> 坑：`@click="handler"` 自动传 event，`@click="handler()"` 不传——需要 event 时得写 `handler($event)`。

### 表单

```html
<input v-model="message">
<textarea v-model="message"></textarea>
<select v-model="selected"><option>A</option></select>
<input type="radio" value="One" v-model="picked">
<input type="checkbox" v-model="agreed">                  <!-- 布尔 -->
<input type="checkbox" value="a" v-model="list">          <!-- 数组 -->
<input v-model.trim="name">     <!-- 去首尾空格 -->
<input v-model.number="age">    <!-- 转数字 -->
<input v-model.lazy="msg">      <!-- 失焦/回车才更新 -->
```

`v-model` 是语法糖：`<input v-model="msg">` 等于 `<input :value="msg" @input="msg = $event.target.value">`。

> 坑：`<input type="number" v-model="age">` 拿到的 `age` **仍是字符串**，`age + 1` 会变 `"251"`。加 `.number`。

## 组件

```vue
<!-- components/TaskItem.vue -->
<script setup>
const props = defineProps({ task: { type: Object, required: true } })
const emit = defineEmits(['done', 'remove'])
</script>

<template>
  <li>
    <input type="checkbox" :checked="task.done" @change="emit('done', task.id)">
    {{ task.text }}
    <button @click="emit('remove', task.id)">x</button>
  </li>
</template>
```

```vue
<!-- 父组件 -->
<TaskItem v-for="t in tasks" :key="t.id" :task="t" @done="toggle" @remove="remove" />
```

`defineProps` / `defineEmits` 是**编译宏**，不用 import。

### 数据流铁律

```
父 ──props（只读，往下）──> 子
父 <──emit（通知，往上）─── 子
```

子组件不能改 props。想改，就 `emit` 让父去改。

> 坑：子组件里写 `props.task.done = true` **不报错**（改的是同一个引用对象），但父组件状态被悄悄改了，来源不可追踪。最难查的一类 bug。

### 插槽与动态组件

```vue
<div class="card"><slot name="header">默认标题</slot><slot /></div>   <!-- 子：留口子 -->
<Card><template #header>我的标题</template><p>正文</p></Card>        <!-- 父：填内容 -->
<component :is="currentView" />                                    <!-- 按变量切换 -->
const Editor = defineAsyncComponent(() => import('./Editor.vue'))  <!-- 用到才下载 -->
```

> 坑：路由和重型组件（富文本、图表库）一定要懒加载，否则首屏全打进来。判断标准：用户进首页时用不到它。

## 生命周期

```js
import { onMounted, onUnmounted } from 'vue'

onMounted(() => { /* DOM 已挂载，可以操作 DOM / 发请求 */ })
onUnmounted(() => { /* 清定时器、断 WebSocket、移除全局监听 */ })
```

流程：`setup` → `beforeMount` → `mounted` → 更新 → `beforeUnmount` → `unmounted`。[官方图](https://cn.vuejs.org/guide/essentials/lifecycle.html#lifecycle-diagram)最准。

> 坑：`onMounted` 里发请求是常规操作，但别忘 `onUnmounted` 里清理。定时器、`addEventListener`、WebSocket、`requestAnimationFrame` 不清理就是内存泄漏 + 组件销毁后还在跑。
>
> 坑：`onMounted` 时子组件 DOM 可能还没赋值，要读用 `await nextTick()`。
## 路由 vue-router

**三句话说完它是干什么的：**

1. 把 URL 和组件对应起来 —— 地址变了就换显示哪个页面，不刷新整页。
2. 负责跳转和读参数 —— `router.push('/a')` 跳页，`useRoute().params.id` 读 URL 里的 `1`。
3. 管"能不能进" —— 进页面前拦一下（守卫），没登录就踢到登录页。

日常只用这四行：

```js
routes: [{ path: '/user/:id', component: UserView }]            // 配对应
router.push('/user/1')                                          // 跳
const id = useRoute().params.id                                 // 读
router.beforeEach((to) => isLoggedIn() || { name: 'login' })    // 拦
```

下面是细节，用到了再查。

```js
// router/index.js
import { createRouter, createWebHashHistory } from 'vue-router'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', name: 'home', component: () => import('@/views/HomeView.vue') },
    { path: '/user/:id', name: 'user', component: () => import('@/views/UserView.vue'), props: true },
    { path: '/:pathMatch(.*)*', redirect: '/' },     // 兜底，别留白屏
  ],
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach((to, from) => {
  if (to.meta.requiresAuth && !isLoggedIn()) return { name: 'login' }
  // 返回 false 取消，返回路由对象重定向，返回 true / 不返回则放行
})

export default router
```

页面里渲染的位置：`<RouterView />`

跳转：`<RouterLink :to="{ name: 'user', params: { id: 1 } }">用户</RouterLink>`；JS 里 `useRouter()` 拿实例后 `router.push('/about')` / `router.back()`。

### history vs hash

用 `createWebHashHistory()` 的 URL 带 `/#/`，但服务器不需要任何配置；用 `createWebHistory()` 的 URL 干净，但服务器必须配“找不到就回 index.html”，否则刷新 404。

静态托管（GitHub Pages、直接开 HTML 文件）用 hash，有自己的服务器 / Vercel / Netlify 配转发用 history。

## keep-alive 缓存组件

缓存不活跃的组件实例，而不是销毁。切回来状态还在，不重新渲染。

```vue
<keep-alive><RouterView /></keep-alive>
```

完整时序：

1. 首次访问 `/a`：A 渲染挂载，触发 `mounted`
2. 切到 `/b`：A 被缓存，触发 **`deactivated`**；B 挂载，`mounted`
3. 切回 `/a`：B 缓存触发 `deactivated`；A **从缓存恢复，触发 `activated`**，**不再触发 `mounted`**

> 坑：被缓存的组件 `onMounted` 只跑第一次。想"每次回到这个页面"刷新数据，用 `onActivated`，不是 `onMounted`。
>
> 坑：`keep-alive` 占内存，缓存的越多越占。用 `:include` / `:max` 限制范围。

## 状态管理 Pinia

只有"多个不相关的组件都要用"的状态才进 store（用户信息、购物车、主题）。

```js
// stores/user.js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useUserStore = defineStore('user', () => {
  const profile = ref(null)
  const isLoggedIn = computed(() => !!profile.value)

  async function login(form) { profile.value = (await api.login(form)).data }
  function logout() { profile.value = null }

  return { profile, isLoggedIn, login, logout }
})
```

```js
// 组件里
const user = useUserStore()
user.isLoggedIn
```

> 坑：不要什么状态都往 store 塞。父子用 props/emit，兄弟提起共同父级（状态提升），组件自己的状态就放组件里。

## 请求 axios

```js
// api/request.js
import axios from 'axios'

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE,
  timeout: 10000,
})

request.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

request.interceptors.response.use(
  (res) => res.data,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      location.href = '/login'
    }
    return Promise.reject(err)
  }
)
export default request
```

```js
// api/todo.js
export const getTodoList = () => request.get('/todos')
export const createTodo = (data) => request.post('/todos', data)
```

**校验分工**：规则从后端接口拿 → 前端实时提示（`computed` 或 `rules`，这是体验）→ **后端最终验证（这是安全，前端能被绕过）** → 错误信息回显到对应字段。

> 坑：`import.meta.env.VITE_*` 只有 `VITE_` 开头才会注入前端，前缀不对拿到 `undefined`。
>
> 坑：`baseURL` 别写死 `http://localhost:8080`，打包后线上也会去请求本地。
>
> 坑：权限判断（"能不能删这条数据"）写在前端 = 没有权限判断。

## 浏览器存储

| | 容量 | 生命周期 | 随请求自动发送 |
|---|---|---|---|
| `localStorage` | 约 5MB | 手动删才消失 | 否 |
| `sessionStorage` | 约 5MB | 关标签页就清 | 否 |
| `cookie` | 约 4KB | **看 `expires`/`max-age`；不设过期才是 session cookie，关浏览器消失** | 是（同域） |

```js
localStorage.setItem('token', 'xxx')
localStorage.getItem('token')
localStorage.removeItem('token')
```

> 坑：cookie 不是"关浏览器必消失"——设了过期时间就能持久，只有 session cookie 才随浏览器关闭清掉。
>
> 坑：`localStorage` 只存字符串。存对象要 `JSON.stringify`，取出来 `JSON.parse`，取到 `"[object Object]"` 就是忘了 stringify。
>
> 坑：别把密码、长期 token 放 `localStorage`，任何同域脚本都能读，XSS 一挂全丢。

## UI 库

三个常用库（按使用场景分）：

- **Element Plus** —— PC 端 Vue 3，国内项目中后台事实标准：<https://element-plus.org/zh-CN/component/overview.html>
- **Element UI** —— 上一代，只配 Vue 2（老项目里会碰到）：<https://element.eleme.cn/#/zh-CN/component/installation>
- **Vant** —— 移动端 Vue 3，做 H5 / 微信小程序网页：<https://vant-ui.github.io/vant/#/zh-CN/quickstart>

### Element Plus

```bash
npm install element-plus
```
```js
// main.js
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
app.use(ElementPlus)
```

```html
<!-- 栅格：span 满 24，断点 xs/sm/md/lg/xl -->
<el-row :gutter="16"><el-col :xs="24" :sm="12" :md="8">卡片</el-col></el-row>
```

```html
<!-- 弹窗 + 表单校验 -->
<el-dialog v-model="visible" :title="isEdit ? '编辑' : '添加'" :close-on-click-modal="false">
  <el-form :model="form" :rules="rules" label-width="80px">
    <el-form-item label="标题" prop="title">
      <el-input v-model="form.title" />
    </el-form-item>
  </el-form>
  <template #footer>
    <el-button @click="visible = false">取消</el-button>
    <el-button type="primary" @click="save">确定</el-button>
  </template>
</el-dialog>
```

> 坑：`el-form-item` 想显示校验错误**必须写 `prop`**，否则 `rules` 找不到字段，永远不报错也不提示。

## 部署

```bash
npm run build      # 产物在 dist/
npm run preview    # 本地预览产物，能暴露 base 路径问题
```

子路径部署（GitHub Pages 的 `/repo-name/`）必须配 `base`：

```js
// vite.config.js
export default defineConfig({ base: '/my-project/' })   // 前后都要有斜杠
```

> 坑：`base` 配错的表现是"本地正常，线上白屏 + 一堆 404"——HTML 里引的 `/assets/index.js` 指向域名根目录，而文件在 `/my-project/assets/`。

## 调试

前端的难不在写，在**东西不在一个地方**：状态在 JS、结构在 DOM、数据在请求、框架内部还藏了一层。所以先问一句“错在哪一层”，再找对应面板。

### console.log（状态层）

```js
console.log(task)
console.table(list)                      // 数组/对象列表，表格形式，清楚十倍
console.log(JSON.parse(JSON.stringify(task)))   // 打快照
```

**`console.log` 打的是引用，不是当时的快照。** 对象后来被改了，你展开看到的是改之后的值，会误导你半天。要看当时那一刻，用 JSON 转一遍或 `structuredClone`。

### debugger（代码层）

在代码里写一行就停，等价于 Python 的 `pdb.set_trace()`：

```js
function add() {
  debugger          // 执行到这里暂停
  tasks.value.push(...)
}
```

比手写 `debugger` 更方便的是 **Sources 面板左侧点行号**下断点（不改代码），右键行号还能加**条件断点**——循环第 500 次才停，不用手动按 499 次 F10。

**断点下在哪**：`setup()` 里、`computed` 函数里、事件处理函数里。**别下在模板里**——模板是编译出来的，行号对不上。

### `{{ }}` 探针（模板层）

怀疑“模板里拿到的东西跟你以为的不一样”时，直接在页面上把它打出来：

```html
<pre>{{ typeof task }} / {{ task }}</pre>
```

`<pre>` 保留换行和空格，对象能看到展开内容。这一步能分清最难缠的几种情况：

| 页面上显示 | 真实情况 |
|---|---|
| `undefined / ` | 根本没传进来，props 名字拼错或数据还没回来 |
| `object / {}` | 传了个空对象，接口返回了空 |
| `object / [  ]` | 空数组，`v-if="list"` 会是真，要用 `list.length` |
| `string / 1` | 拿到的是字符串 `"1"` 不是数字 `1` |
| `number / 0` | 0 是假值，别用 `v-if="count"` |

> 坑：`v-if="list"` 和 `v-if="list.length"` 差别很大——空数组是真值，前者会渲染一片空白。

### window.__dbg（把内部状态交给控制台）

`<script setup>` 里的变量是**模块作用域**，控制台里直接敲 `tasks` 会报 `ReferenceError`。想用手改状态、手动复现，就主动挂出去：

```js
window.__dbg = { tasks, draft, filter, visible }
```

然后控制台里就能：

```js
__dbg.tasks.value.push({ id: 99, text: '控制台加的', done: false })
// → 页面真的多一条，不用改代码不用刷新

__dbg.filter.value = 'done'
// → 筛选状态被改，列表跟着变
```

**意义**：能在控制台里手动造出问题，就不用反复改代码 + 刷新来复现。改完刷新页面即恢复（都在内存里）。调试完记得删掉这行，别带上线。

### 报错定位三步

1. **看红字第一行**：是 `TypeError`（写法错）还是 `ReferenceError`（名字错）还是网络错
2. **点栈里第一行你的文件名**：直接跳到出错的那行，不是猜
3. **看 Network 面板**：请求有没有发出去、状态码多少、返回体是什么

> 坑：`Cannot read properties of undefined (reading 'xxx')` 十次有八次是**数据还没回来就开始渲染**，要么加 `v-if="data"`，要么用可选链 `data?.xxx`。

## 坑清单

1. `ref` 接受任何值，`reactive` 只接受对象（常被记反）
2. `ref([])` 要 `list.value.push(x)`，不是 `list.push(x)`
3. `:id="x"` 和 `id="x"` 差一个冒号，差一个量级的 bug
4. `v-for` 的 `:key` 用 `id` 不用 `index`
5. `type="number"` 的 `v-model` 仍是字符串，要 `.number`
6. 子组件改 `props.xxx.yyy` 不报错但破坏数据流
7. `keep-alive` 缓存后 `onMounted` 只跑一次，要刷新用 `onActivated`
8. `onUnmounted` 里必须清定时器 / 监听 / WebSocket / rAF
9. `watch` 监听对象内部属性要 `deep: true`
10. cookie 不设过期才是 session cookie，设了能持久
11. `localStorage` 只能存字符串，对象要 stringify
12. `el-form-item` 不写 `prop` 校验永不生效
13. 子路径部署要配 `base`，配错白屏 + 404
14. `history` 模式 + 静态托管 = 刷新 404
15. `import.meta.env.VITE_*` 前缀不对拿到 `undefined`

## nextTick

改完状态后想立刻读更新后的 DOM：`count.value++` → `await nextTick()` → `el.textContent` 才是新值。记住一条：**Vue 的 DOM 更新是异步的，一批修改只触发一次渲染。**
