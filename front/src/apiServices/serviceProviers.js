export const fetchAllServiceProviders = async (data) => {
    try {
        const response = await axios.post(`/api/auth/ServiceProvider/filterAllUsers`);
        return response
    } catch (error) {
        return error
    }
}