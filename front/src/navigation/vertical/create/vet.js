import appConfig from "@/services/appConfig";

const isSuperAdmin = appConfig.user_role === 'superAdmin'

export default [
  { heading: 'Settings' },
  {
    title: 'Vet Settings',
    icon: { icon: 'tabler-settings-filled', color: 'primary' },
    children: [
      {
        title: 'Default/Vet Templates',
        value: 'module',
        icon: { icon: 'tabler-square-plus' },
        to: {
          name: 'superAdmin-Vet-MainPage',
          query: { userId: appConfig.USER_ID },
        },
      },
      // Conditionally include Prescription item
      ...(!isSuperAdmin ? [{
        title: 'Prescription',
        value: 'prescription',
        icon: { icon: 'tabler-pencil-plus' },
        to: {
          name: 'superAdmin-Vet-prescription',
          query: { userId: appConfig.USER_ID },
        },
      }] : []),
    ],
  },
]


// import appConfig from "@/services/appConfig";


// export default [
//   {heading: 'Settings'},
//   {
//     title: 'Vet Settings',
//     icon: {icon: 'tabler-settings-filled', color: 'primary'},
//     children: [
//        {
//         title: 'Default/Vet Templates',
//         value: 'module',
//         icon: { icon: 'tabler-square-plus'},
//         to: {
//           name: 'superAdmin-Vet-MainPage',
//           query: { userId: appConfig.USER_ID },
//         },
//       },
//       // {
//       //   title: 'Module',
//       //   value: 'module',
//       //   icon: { icon: 'tabler-square-plus'},
//       //   to: {
//       //     name: 'superAdmin-Vet-CreateDynamicModule',
//       //     query: { userId: appConfig.USER_ID },
//       //   },
//       // },
//       // {
//       //   title: 'Module Property',
//       //   value: 'createParameters',
//       //   icon: { icon: 'tabler-square-plus'},
//       //   to: {
//       //     name: 'superAdmin-Vet-PrescriptionTemplates',
//       //     query: { userId: appConfig.USER_ID },
//       //   },
//       // },
//       // {
//       //   title: 'Property Values',
//       //   value: 'paramValues',
//       //   icon: { icon: 'tabler-square-plus'},
//       //   to: {
//       //     name: 'superAdmin-default-createValuesForParams',
//       //   },
//       // },
//       // {
//       //   title: 'Prescription',
//       //   value: 'prescription',
//       //   icon: { icon: 'tabler-pencil-plus'},
//       //   to: {
//       //     // name: 'superAdmin-Vet-precriptionValues',
//       //     name: 'superAdmin-Vet-TestPrescription',
//       //     query: { userId: appConfig.USER_ID },
//       //   },
//       // },
//       // {
//       //   title: 'newpres',
//       //   value: 'prescription',
//       //   icon: { icon: 'tabler-pencil-plus'},
//       //   to: {
//       //     // name: 'superAdmin-Vet-precriptionValues',
//       //     name: 'superAdmin-Vet-newPres',
//       //     query: { userId: appConfig.USER_ID },
//       //   },
//       // },
//       {
//         title: 'Prescription',
//         value: 'prescription',
//         icon: { icon: 'tabler-pencil-plus'},
//         to: {
//           // name: 'superAdmin-Vet-precriptionValues',
//           name: 'superAdmin-Vet-prescription',
//           query: { userId: appConfig.USER_ID },
//         },
//       },
//     ],
//      badgeContent: "",
//     badgeClass: "bg-primary",
//   },
//   // {
//   //   title: 'Default',
//   //   icon: {icon: 'tabler-playlist-add',  color: 'primary'},
//   //   children: [
//   //     {
//   //       title: 'Pet Types & Breeds',
//   //       value: 'petTypes',
//   //       icon: { icon: 'tabler-square-plus'},
//   //       to: {
//   //         name: 'superAdmin-default-DynamicPetSpecies',
//   //       },
//   //     },
//   //   ],
//   //   badgeContent: "",
//   //   badgeClass: "bg-primary",
    
//   // }
// ] 