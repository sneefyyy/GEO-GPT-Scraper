'use client'

import { useState, useEffect } from 'react'

interface ProductEntry {
  product_name: string
  stores: string[]
  price: string
  source: string
}

interface StoreEntry {
  store_name: string
  products_carried: string[]
  url: string
  mentions: number
}

interface SourceEntry {
  site_name: string
  title: string
  url: string
  domain: string
}

interface GeoAnalysis {
  products_table: ProductEntry[]
  stores_table: StoreEntry[]
  sources_table: SourceEntry[]
  analysis: {
    total_products_found: number
    total_stores_found: number
    total_sources_found: number
    brand_mentions: Record<string, number>
    store_mentions: Record<string, number>
    share_of_voice: Record<string, number>
    sentiment: string
    authority: string
    depth: string
    key_findings: string[]
  }
}

export default function Home() {
  const [data, setData] = useState<GeoAnalysis | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const fetchReport = async () => {
    try {
      setLoading(true)
      setError('')
      
      const response = await fetch('/api/report')
      
      if (!response.ok) {
        const errorData = await response.json()
        console.error('API Error:', errorData)
        throw new Error(errorData.error || 'Failed to load report')
      }
      
      const jsonData = await response.json()
      console.log('Report loaded successfully:', Object.keys(jsonData))
      setData(jsonData)
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Failed to load the GEO analysis report'
      console.error('Error fetching report:', errorMessage, err)
      setError(errorMessage)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchReport()
  }, [])

  const getMaxValue = (data: Array<{ count: number }>) => {
    return Math.max(...data.map(d => d.count), 1)
  }

  const getPriorityColor = (priority: string) => {
    switch(priority.toLowerCase()) {
      case 'high': return 'bg-red-900/40 text-red-300 border-red-500/50'
      case 'medium': return 'bg-yellow-900/40 text-yellow-300 border-yellow-500/50'
      case 'low': return 'bg-blue-900/40 text-blue-300 border-blue-500/50'
      default: return 'bg-gray-700/40 text-gray-300 border-gray-500/50'
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-black via-gray-900 to-orange-900">
      {/* Header */}
      <header className="bg-black shadow-lg border-b border-orange-500/20 sticky top-0 z-10 backdrop-blur-sm bg-opacity-95">
        <div className="max-w-7xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold bg-gradient-to-r from-orange-500 to-orange-300 bg-clip-text text-transparent">
                GEO Analysis Dashboard
              </h1>
              <p className="text-gray-400 mt-1 text-sm">Generative Engine Optimization Insights</p>
            </div>
            <button
              onClick={fetchReport}
              disabled={loading}
              className="px-4 py-2 bg-orange-600 text-white rounded-lg hover:bg-orange-700 transition-all flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed shadow-lg hover:shadow-orange-500/50"
            >
              <svg className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
              {loading ? 'Loading...' : 'Refresh'}
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {loading && !data && (
          <div className="flex items-center justify-center py-20">
            <div className="text-center">
              <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-orange-500 mx-auto mb-4"></div>
              <p className="text-gray-300">Loading GEO analysis...</p>
            </div>
          </div>
        )}

        {error && (
          <div className="bg-red-900/30 border border-red-500/50 rounded-lg p-6 text-center backdrop-blur-sm">
            <svg className="w-12 h-12 text-red-400 mx-auto mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <p className="text-red-200 font-medium">{error}</p>
            <p className="text-red-300 text-sm mt-2">
              {error.includes('not found') 
                ? 'Run the scraper to generate a report: python3 scraper.py' 
                : 'Check the browser console for more details'}
            </p>
          </div>
        )}

        {!loading && data && (
          <div className="space-y-6">
            {/* Key Findings */}
            {data.analysis?.key_findings && data.analysis.key_findings.length > 0 && (
              <div className="bg-gray-800/50 rounded-xl shadow-xl border border-orange-500/20 p-6 backdrop-blur-sm">
                <h2 className="text-2xl font-bold text-orange-400 mb-4 flex items-center gap-2">
                  <span className="text-2xl">📊</span>
                  Key Findings
                </h2>
                <div className="space-y-3">
                  {data.analysis.key_findings.map((finding, idx) => (
                    <div key={idx} className="flex items-start gap-3 bg-gray-900/50 p-4 rounded-lg border border-orange-500/10">
                      <span className="text-orange-500 font-bold flex-shrink-0 text-lg">•</span>
                      <span className="text-gray-200">{finding}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Analysis Metrics */}
            {data.analysis && (
              <div className="bg-gray-800/50 rounded-xl shadow-xl border border-orange-500/20 p-6 backdrop-blur-sm">
                <h2 className="text-2xl font-bold text-orange-400 mb-4 flex items-center gap-2">
                  <span className="text-2xl">📈</span>
                  Analysis Summary
                </h2>
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
                  <div className="text-center p-4 bg-gradient-to-br from-orange-900/50 to-orange-800/30 rounded-lg border border-orange-500/30">
                    <p className="text-3xl font-bold text-orange-400">{data.analysis.total_products_found}</p>
                    <p className="text-sm text-orange-200 font-medium mt-1">Products</p>
                  </div>
                  <div className="text-center p-4 bg-gradient-to-br from-orange-900/50 to-orange-800/30 rounded-lg border border-orange-500/30">
                    <p className="text-3xl font-bold text-orange-400">{data.analysis.total_stores_found}</p>
                    <p className="text-sm text-orange-200 font-medium mt-1">Stores</p>
                  </div>
                  <div className="text-center p-4 bg-gradient-to-br from-orange-900/50 to-orange-800/30 rounded-lg border border-orange-500/30">
                    <p className="text-3xl font-bold text-orange-400">{data.analysis.total_sources_found}</p>
                    <p className="text-sm text-orange-200 font-medium mt-1">Sources</p>
                  </div>
                  <div className="text-center p-4 bg-gradient-to-br from-orange-900/50 to-orange-800/30 rounded-lg border border-orange-500/30">
                    <p className="text-3xl font-bold text-orange-400">{Object.keys(data.analysis.brand_mentions).length}</p>
                    <p className="text-sm text-orange-200 font-medium mt-1">Brands</p>
                  </div>
                  <div className="text-center p-4 bg-gradient-to-br from-orange-900/50 to-orange-800/30 rounded-lg border border-orange-500/30">
                    <p className="text-3xl font-bold text-orange-400">{Object.keys(data.analysis.store_mentions).length}</p>
                    <p className="text-sm text-orange-200 font-medium mt-1">Retailers</p>
                  </div>
                  <div className="text-center p-4 bg-gradient-to-br from-orange-900/50 to-orange-800/30 rounded-lg border border-orange-500/30">
                    <p className="text-3xl font-bold text-orange-400 capitalize">{data.analysis.sentiment}</p>
                    <p className="text-sm text-orange-200 font-medium mt-1">Sentiment</p>
                  </div>
                </div>
              </div>
            )}

            {/* Brand Mentions */}
            {data.analysis?.brand_mentions && Object.keys(data.analysis.brand_mentions).length > 0 && (
              <div className="bg-gray-800/50 rounded-xl shadow-xl border border-orange-500/20 p-6 backdrop-blur-sm">
                <h2 className="text-2xl font-bold text-orange-400 mb-4 flex items-center gap-2">
                  <span className="text-2xl">🏷️</span>
                  Brand Mentions
                </h2>
                <div className="space-y-3">
                  {Object.entries(data.analysis.brand_mentions)
                    .sort(([, a], [, b]) => (b as number) - (a as number))
                    .map(([brand, count], idx) => {
                      const maxCount = Math.max(...Object.values(data.analysis.brand_mentions))
                      const percentage = ((count as number) / maxCount) * 100
                      return (
                        <div key={idx} className="space-y-1">
                          <div className="flex justify-between items-center">
                            <span className="font-medium text-gray-200">{brand}</span>
                            <span className="text-sm text-gray-400">{count} mentions</span>
                          </div>
                          <div className="w-full bg-gray-700/50 rounded-full h-3 overflow-hidden">
                            <div 
                              className="bg-gradient-to-r from-orange-600 to-orange-400 h-3 rounded-full transition-all duration-500"
                              style={{ width: `${percentage}%` }}
                            ></div>
                          </div>
                        </div>
                      )
                    })}
                </div>
              </div>
            )}

            {/* Share of Voice */}
            {data.analysis?.share_of_voice && Object.keys(data.analysis.share_of_voice).length > 0 && (
              <div className="bg-gray-800/50 rounded-xl shadow-xl border border-orange-500/20 p-6 backdrop-blur-sm">
                <h2 className="text-2xl font-bold text-orange-400 mb-4 flex items-center gap-2">
                  <span className="text-2xl">📢</span>
                  Share of Voice
                </h2>
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {Object.entries(data.analysis.share_of_voice)
                    .sort(([, a], [, b]) => (b as number) - (a as number))
                    .map(([brand, percentage], idx) => (
                      <div key={idx} className="bg-gray-900/50 rounded-lg p-4 border border-orange-500/20">
                        <p className="font-semibold text-gray-200">{brand}</p>
                        <p className="text-3xl font-bold text-orange-400 mt-2">{percentage}%</p>
                        <div className="w-full bg-gray-700 rounded-full h-2 mt-2">
                          <div 
                            className="bg-orange-500 h-2 rounded-full"
                            style={{ width: `${percentage}%` }}
                          ></div>
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            )}

            {/* AI Analysis */}
            {data.analysis && (
              <div className="bg-gray-800/50 rounded-xl shadow-xl border border-orange-500/20 p-6 backdrop-blur-sm">
                <h2 className="text-2xl font-bold text-orange-400 mb-4 flex items-center gap-2">
                  <span className="text-2xl">🤖</span>
                  AI Analysis
                </h2>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-orange-900/30 rounded-lg p-4 border border-orange-500/30">
                    <p className="text-sm text-orange-300 font-medium">Sentiment</p>
                    <p className="text-2xl font-bold text-orange-100 capitalize">{data.analysis.sentiment}</p>
                  </div>
                  <div className="bg-orange-900/30 rounded-lg p-4 border border-orange-500/30">
                    <p className="text-sm text-orange-300 font-medium">Authority</p>
                    <p className="text-2xl font-bold text-orange-100 capitalize">{data.analysis.authority}</p>
                  </div>
                  <div className="bg-orange-900/30 rounded-lg p-4 border border-orange-500/30">
                    <p className="text-sm text-orange-300 font-medium">Depth</p>
                    <p className="text-2xl font-bold text-orange-100 capitalize">{data.analysis.depth}</p>
                  </div>
                </div>
              </div>
            )}

            {/* Products Table */}
            {data.products_table && data.products_table.length > 0 && (
              <div className="bg-gray-800/50 rounded-xl shadow-xl border border-orange-500/20 p-6 backdrop-blur-sm">
                <h2 className="text-2xl font-bold text-orange-400 mb-4 flex items-center gap-2">
                  <span className="text-2xl">�️</span>
                  Products Found
                </h2>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b-2 border-orange-500/30">
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Product</th>
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Price</th>
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Stores</th>
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Source</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.products_table.map((product, idx) => (
                        <tr key={idx} className="border-b border-orange-500/10 hover:bg-gray-700/30">
                          <td className="py-3 px-4 font-medium text-gray-200 max-w-xs truncate" title={product.product_name}>
                            {product.product_name}
                          </td>
                          <td className="py-3 px-4 text-gray-300">{product.price}</td>
                          <td className="py-3 px-4 text-gray-300">
                            <div className="flex flex-wrap gap-1">
                              {product.stores.slice(0, 3).map((store, sidx) => (
                                <span key={sidx} className="inline-block px-2 py-1 bg-orange-900/40 text-orange-300 rounded text-xs border border-orange-500/30">
                                  {store}
                                </span>
                              ))}
                              {product.stores.length > 3 && (
                                <span className="text-xs text-gray-500">+{product.stores.length - 3} more</span>
                              )}
                            </div>
                          </td>
                          <td className="py-3 px-4 text-gray-300 capitalize">{product.source}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Stores Table */}
            {data.stores_table && data.stores_table.length > 0 && (
              <div className="bg-gray-800/50 rounded-xl shadow-xl border border-orange-500/20 p-6 backdrop-blur-sm">
                <h2 className="text-2xl font-bold text-orange-400 mb-4 flex items-center gap-2">
                  <span className="text-2xl">🏪</span>
                  Stores Found
                </h2>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b-2 border-orange-500/30">
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Store</th>
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Mentions</th>
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Products Carried</th>
                        <th className="text-center py-3 px-4 font-semibold text-orange-300">Link</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.stores_table.map((store, idx) => (
                        <tr key={idx} className="border-b border-orange-500/10 hover:bg-gray-700/30">
                          <td className="py-3 px-4 font-medium text-gray-200">{store.store_name}</td>
                          <td className="py-3 px-4 text-gray-300">{store.mentions}</td>
                          <td className="py-3 px-4 text-gray-300">
                            <div className="flex flex-wrap gap-1">
                              {store.products_carried.slice(0, 2).map((product, pidx) => (
                                <span key={pidx} className="inline-block px-2 py-1 bg-orange-900/40 text-orange-300 rounded text-xs border border-orange-500/30">
                                  {product.length > 20 ? product.substring(0, 20) + '...' : product}
                                </span>
                              ))}
                              {store.products_carried.length > 2 && (
                                <span className="text-xs text-gray-500">+{store.products_carried.length - 2} more</span>
                              )}
                            </div>
                          </td>
                          <td className="py-3 px-4 text-center">
                            {store.url && (
                              <a 
                                href={store.url} 
                                target="_blank" 
                                rel="noopener noreferrer"
                                className="text-orange-400 hover:text-orange-300 transition-colors"
                              >
                                <svg className="w-5 h-5 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                                </svg>
                              </a>
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Sources Table */}
            {data.sources_table && data.sources_table.length > 0 && (
              <div className="bg-gray-800/50 rounded-xl shadow-xl border border-orange-500/20 p-6 backdrop-blur-sm">
                <h2 className="text-2xl font-bold text-orange-400 mb-4 flex items-center gap-2">
                  <span className="text-2xl">📚</span>
                  Sources Cited
                </h2>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b-2 border-orange-500/30">
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Site</th>
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Title</th>
                        <th className="text-left py-3 px-4 font-semibold text-orange-300">Domain</th>
                        <th className="text-center py-3 px-4 font-semibold text-orange-300">Link</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.sources_table.map((source, idx) => (
                        <tr key={idx} className="border-b border-orange-500/10 hover:bg-gray-700/30">
                          <td className="py-3 px-4 font-medium text-gray-200">{source.site_name}</td>
                          <td className="py-3 px-4 text-gray-300 max-w-xs truncate" title={source.title}>
                            {source.title}
                          </td>
                          <td className="py-3 px-4 text-gray-300">{source.domain}</td>
                          <td className="py-3 px-4 text-center">
                            <a 
                              href={source.url} 
                              target="_blank" 
                              rel="noopener noreferrer"
                              className="text-orange-400 hover:text-orange-300 transition-colors"
                            >
                              <svg className="w-5 h-5 mx-auto" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                              </svg>
                            </a>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  )
}
