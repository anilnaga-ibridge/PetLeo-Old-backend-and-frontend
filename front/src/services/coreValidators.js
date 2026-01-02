// src/composables/disableHelper.js (or wherever you store shared logic)

import { ref, onMounted } from 'vue'
import appConfig from '@/services/appConfig'

export const isDisable = ref(false)

export const ToDisableMethod = () => {
  isDisable.value = appConfig.user_role === 'individual'
}

export const useDisableLogic = () => {
  onMounted(() => {
    ToDisableMethod()
  })

  return {
    isDisable,
    ToDisableMethod,
  }
}
