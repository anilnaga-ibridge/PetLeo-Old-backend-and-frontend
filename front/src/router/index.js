import { canNavigate } from '@layouts/plugins/casl'
import { setupLayouts } from 'virtual:generated-layouts'
import { createRouter, createWebHistory } from 'vue-router'
import routes from '~pages'
import { isUserLoggedIn } from './utils'
import appConfig from '@/services/appConfig'

const services = ref([])

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // ℹ️ We are redirecting to different pages based on user_role.
    // NOTE: Role is just for UI purposes. ACL is based on abilities.
    {
      path: '/',
      // eslint-disable-next-line sonarjs/cognitive-complexity
      redirect: to => {

        const userData = JSON.parse(localStorage.getItem('userData') || '{}')
        const user_role = (userData && userData.user_role) ? userData.user_role.toLowerCase() : null

        services.value = userData.services
          console.log('router-user_role', user_role);
        //subuser
        if (user_role === 'subuser') {
           return { name: 'serviceProvider-dashboards-analytics', query: { userId: userData.user ? userData.user : appConfig.USER_ID } }
        }

        if (user_role === 'superadmin') {
          console.log('router-superadmin', user_role);
          return { name: `superAdmin-dashboard` }

        }
        if (user_role === 'company' || user_role === 'individual') {
          return { name: 'serviceProvider-dashboards-analytics', query: { userId: userData.id ? userData.id : appConfig.USER_ID } }
        }

        if (user_role === 'boarder' || user_role === 'dayCaretaker' || user_role === 'groomer' || user_role === 'petSitter' || 
          user_role === 'petStore' || user_role === 'training' || user_role === 'veterinarian' || user_role === 'walker') {
          
          return { name: 'serviceProvider-dashboards-analytics', query: { userId: userData.id ? userData.id : appConfig.USER_ID }}
        }

        if (user_role === 'client') {
          return { name: 'access-control' }

        }

        return { name: 'serviceProvider-login', query: to.query }
      },

    },
    {
      path: '/pages/user-profile',
      redirect: () => ({ name: 'pages-user-profile-tab', params: { tab: 'profile' } }),
    },
    {
      path: '/pages/account-settings',
      redirect: () => ({ name: 'pages-account-settings-tab', params: { tab: 'account' } }),
    },
    // Redirects for common typos / casing variants to the real SuperAdmin login
    {
      path: '/supeAdmin/adminLogin',
      redirect: '/superAdmin/adminLogin',
    },
    // {
    //   path: '/supeAdmin/adminlogin',
    //   redirect: '/superAdmin/adminlogin',
    // },
    // {
    //   path: '/superAdmin/adminLogin',
    //   redirect: '/superAdmin/adminlogin',
    // },
    ...setupLayouts(routes),
  ],
})


// Docs: https://router.vuejs.org/guide/advanced/navigation-guards.html#global-before-guards
router.beforeEach((to, from, next) => {
  const isLoggedIn = isUserLoggedIn()



  // ℹ️ Commented code is legacy code

  if (!canNavigate(to)) {
    // Redirect to login if not logged in
    // ℹ️ Only add `to` query param if `to` route is not index route
    if (!isLoggedIn)
      return next({ name: 'serviceProvider-login', query: { to: to.name !== 'index' ? to.fullPath : undefined } })

    // If logged in => not authorized
    return next({ name: 'not-authorized' })
  }

  // Redirect if logged in
  if (to.meta.redirectIfLoggedIn && isLoggedIn)
    next('/')

  return next()


  // if (canNavigate(to)) {
  //   if (to.meta.redirectIfLoggedIn && isLoggedIn)
  //     return '/'
  // }
  // else {
  //   if (isLoggedIn)
  //     return { name: 'not-authorized' }
  //   else
  //     console.log('i am in else')

  //   return { name: 'mainlogin', query: { to: to.name !== 'index' ? to.fullPath : undefined } }
  // }
})
export default router
