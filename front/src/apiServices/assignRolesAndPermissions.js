 
 const filterPermissions=ref(null);
 const fetchPermissions= (route) =>{
    
    try {
        let routeQueryData = route.query.filter ? route.query.filter : null;
        
         filterPermissions.value = JSON.parse(routeQueryData);
        
        return filterPermissions.value;
    } catch (error) {
        return null;
    }
}

const hasPermission = (action) => {
    return computed(() => filterPermissions.value?.[action] ?? true);
};

export { fetchPermissions, hasPermission };


