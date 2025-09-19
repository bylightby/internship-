import { createStore } from 'vuex'
import auth from './modules/auth'
import tasks from './modules/tasks'
import users from './modules/users'
import notifications from './modules/notifications'
import analytics from './modules/analytics'

export default createStore({
  modules: {
    auth,
    tasks,
    users,
    notifications,
    analytics
  }
}) 