import appConfig from "@/services/appConfig";

export default [
    { heading: 'Create Categories' },
    {
        title: 'Categories',
        icon: { icon: 'tabler-playlist-add' },
        to: {
            name: 'services-CreateCategory-CreateCategoriesForAllServices',
            query: { userId: appConfig.USER_ID },
        },
    },
]