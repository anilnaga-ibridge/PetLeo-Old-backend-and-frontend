import appConfig from "@/services/appConfig";

export default [
    { heading: 'Create Plans' },
     {
        title: 'Plans',
        icon: { icon: 'tabler-coin'},
        to: {
          name: 'superAdmin-CreatePlans-plans',
          query: { userId: appConfig.USER_ID}
        },
    },
  ]