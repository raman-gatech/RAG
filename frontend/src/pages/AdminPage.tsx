import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import axios from 'axios'

export default function AdminPage() {
  const [file, setFile] = useState<File | null>(null)
  const [policyName, setPolicyName] = useState('')
  const [version, setVersion] = useState('1.0')
  const [validFrom, setValidFrom] = useState('')
  const [uploading, setUploading] = useState(false)

  const { data: policies, refetch } = useQuery({
    queryKey: ['policies'],
    queryFn: async () => {
      const response = await axios.get('/api/policies')
      return response.data
    }
  })

  const { data: jobs } = useQuery({
    queryKey: ['jobs'],
    queryFn: async () => {
      const response = await axios.get('/api/jobs')
      return response.data
    },
    refetchInterval: 2000
  })

  const handleUpload = async () => {
    if (!file || !policyName || !validFrom) {
      alert('Please fill all required fields')
      return
    }

    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)
    formData.append('policy_name', policyName)
    formData.append('version', version)
    formData.append('valid_from', validFrom)

    try {
      await axios.post('/api/upload_policy', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      alert('Policy uploaded successfully!')
      setFile(null)
      setPolicyName('')
      setVersion('1.0')
      setValidFrom('')
      refetch()
    } catch (error: any) {
      alert(`Error: ${error.response?.data?.detail || error.message}`)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="max-w-6xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Admin Panel</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Upload Policy</h2>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-1">Policy Name *</label>
              <input
                type="text"
                value={policyName}
                onChange={(e) => setPolicyName(e.target.value)}
                className="w-full px-3 py-2 border rounded-lg"
                placeholder="Travel Policy"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Version</label>
              <input
                type="text"
                value={version}
                onChange={(e) => setVersion(e.target.value)}
                className="w-full px-3 py-2 border rounded-lg"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">Valid From *</label>
              <input
                type="date"
                value={validFrom}
                onChange={(e) => setValidFrom(e.target.value)}
                className="w-full px-3 py-2 border rounded-lg"
              />
            </div>

            <div>
              <label className="block text-sm font-medium mb-1">PDF File *</label>
              <input
                type="file"
                accept=".pdf"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="w-full px-3 py-2 border rounded-lg"
              />
            </div>

            <button
              onClick={handleUpload}
              disabled={uploading}
              className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
            >
              {uploading ? 'Uploading...' : 'Upload Policy'}
            </button>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-xl font-semibold mb-4">Recent Jobs</h2>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {jobs?.map((job: any) => (
              <div key={job.id} className="p-3 bg-gray-50 rounded border">
                <div className="flex justify-between items-center">
                  <span className="font-medium">{job.job_type}</span>
                  <span className={`px-2 py-1 text-xs rounded ${
                    job.status === 'completed' ? 'bg-green-100 text-green-800' :
                    job.status === 'failed' ? 'bg-red-100 text-red-800' :
                    'bg-blue-100 text-blue-800'
                  }`}>
                    {job.status}
                  </span>
                </div>
                <div className="text-sm text-gray-600 mt-1">
                  {job.current_step} ({job.progress}/{job.total_steps})
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="mt-6 bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-xl font-semibold mb-4">Policies</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {policies?.map((policy: any) => (
            <div key={policy.id} className="p-4 border rounded-lg hover:shadow-md transition">
              <h3 className="font-semibold text-lg">{policy.name}</h3>
              <p className="text-sm text-gray-600 mt-1">{policy.description}</p>
              <p className="text-xs text-gray-500 mt-2">Created: {new Date(policy.created_at).toLocaleDateString()}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
