import { createRouter, createWebHistory } from 'vue-router'
import store from '@/store'

// Import views
const Home = () => import('@/views/Home.vue')
const Login = () => import('@/views/Login.vue')
const Register = () => import('@/views/Register.vue')
const Dashboard = () => import('@/views/Dashboard.vue')
const Tasks = () => import('@/views/Tasks.vue')
const TaskDetail = () => import('@/views/TaskDetail.vue')
const TaskForm = () => import('@/views/TaskForm.vue')
const Users = () => import('@/views/Users.vue')
const UserDetail = () => import('@/views/UserDetail.vue')
const UserForm = () => import('@/views/UserForm.vue')
const Analytics = () => import('@/views/Analytics.vue')
const Profile = () => import('@/views/Profile.vue')
const NotFound = () => import('@/views/NotFound.vue')

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    meta: { requiresAuth: false }
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { requiresAuth: false }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: Dashboard,
    meta: { requiresAuth: true }
  },
  {
    path: '/tasks',
    name: 'Tasks',
    component: Tasks,
    meta: { requiresAuth: true }
  },
  {
    path: '/tasks/new',
    name: 'TaskForm',
    component: TaskForm,
    meta: { requiresAuth: true }
  },
  {
    path: '/tasks/:id',
    name: 'TaskDetail',
    component: TaskDetail,
    meta: { requiresAuth: true },
    props: true
  },
  {
    path: '/tasks/:id/edit',
    name: 'TaskEdit',
    component: TaskForm,
    meta: { requiresAuth: true },
    props: true
  },
  {
    path: '/users',
    name: 'Users',
    component: Users,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/users/new',
    name: 'UserForm',
    component: UserForm,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/users/:id',
    name: 'UserDetail',
    component: UserDetail,
    meta: { requiresAuth: true },
    props: true
  },
  {
    path: '/users/:id/edit',
    name: 'UserEdit',
    component: UserForm,
    meta: { requiresAuth: true, requiresAdmin: true },
    props: true
  },
  {
    path: '/analytics',
    name: 'Analytics',
    component: Analytics,
    meta: { requiresAuth: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: Profile,
    meta: { requiresAuth: true }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: NotFound,
    meta: { requiresAuth: false }
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

// Navigation guards
router.beforeEach(async (to, from, next) => {
  console.log('Navigation guard - to:', to.path)
  console.log('Navigation guard - from:', from.path)
  
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const requiresAdmin = to.matched.some(record => record.meta.requiresAdmin)

  // Initialize auth if token exists but user is not loaded
  if (store.state.auth.token && !store.state.auth.user) {
    try {
      console.log('Loading user profile...')
      await store.dispatch('auth/getProfile')
    } catch (error) {
      console.error('Failed to load user profile:', error)
      store.dispatch('auth/logout')
      next('/login')
      return
    }
  }

  // Get fresh authentication state after potential profile load
  const isAuthenticated = store.getters['auth/isAuthenticated']
  const currentUser = store.state.auth.user

  console.log('Navigation guard - requiresAuth:', requiresAuth)
  console.log('Navigation guard - requiresAdmin:', requiresAdmin)
  console.log('Navigation guard - isAuthenticated:', isAuthenticated)
  console.log('Navigation guard - currentUser:', currentUser)

  // Check authentication
  if (requiresAuth && !isAuthenticated) {
    console.log('Redirecting to login - not authenticated')
    next('/login')
    return
  }

  // Check admin permissions only for admin-specific routes
  if (requiresAdmin && currentUser && currentUser.role !== 'admin') {
    console.log('Redirecting to dashboard - not admin')
    next('/dashboard')
    return
  }

  // Redirect authenticated users away from auth pages
  if (isAuthenticated && (to.name === 'Login' || to.name === 'Register')) {
    console.log('Redirecting to dashboard - already authenticated')
    next('/dashboard')
    return
  }

  // Allow access to all authenticated routes
  if (isAuthenticated && requiresAuth) {
    console.log('Allowing access to authenticated route:', to.path)
    next()
    return
  }

  // Allow access to non-authenticated routes
  if (!requiresAuth) {
    console.log('Allowing access to public route:', to.path)
    next()
    return
  }

  console.log('Navigation guard - proceeding to:', to.path)
  next()
})

export default router 